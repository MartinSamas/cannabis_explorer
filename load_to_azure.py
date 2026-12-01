"""
Cannabis Policy Explorer – načítanie vyčistených dát do Azure SQL Database.

Použitie:
    python load_to_azure.py --schema          # vytvorí tabuľky a pohľady (sql/schema.sql)
    python load_to_azure.py                   # validuje a nahrá data/clean/*.csv
    python load_to_azure.py --upload-raw      # navyše nahrá data/raw/** do Azure Blob Storage

Pripojenie sa berie z premenných prostredia (súbor .env, NEcommitovať):
    DB_URL=mssql+pyodbc://USER:PASSWORD@SERVER.database.windows.net:1433/DBNAME?driver=ODBC+Driver+18+for+SQL+Server&Encrypt=yes
    AZURE_STORAGE_CONNECTION_STRING=...      (len pre --upload-raw)
    BLOB_CONTAINER=raw                       (voliteľné)

Inštalácia: pip install pandas sqlalchemy pyodbc python-dotenv azure-storage-blob
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
CLEAN = ROOT / "data" / "clean"
RAW = ROOT / "data" / "raw"
SCHEMA = ROOT / "sql" / "schema.sql"

REFERENCE_YEAR = 2024          # posledný rok dát NSDUH, určuje policy_group v dim_state_policy
POLICY_YEARS = range(2010, 2026)
GROUPS = {"retail_market", "possession_no_retail", "medical_cbd", "prohibition"}
AGE_GROUPS = {"12+", "12-17", "18-25", "26+", "18+"}

# poradie načítania (rodičia pred deťmi); mazanie ide opačne
LOAD_ORDER = [
    "dim_state", "dim_period", "dim_state_policy", "fact_policy_year",
    "fact_population", "fact_use", "fact_use_change", "fact_sales",
]
REQUIRED = {
    "dim_state": ["state_code", "state_name", "geo_type", "census_region", "census_division"],
    "dim_period": ["period_id", "start_year", "end_year", "survey_era", "sort_order"],
    "dim_state_policy": ["state_code", "medical_year", "cbd_lowthc_year",
                         "adult_use_legal_year", "retail_open_year", "is_czech_like"],
    "fact_population": ["state_code", "year", "pop_total"],
    "fact_use": ["state_code", "period_id", "age_group", "estimate_pct", "ci_low_pct", "ci_high_pct"],
    "fact_use_change": ["state_code", "age_group", "period_from", "period_to", "pct_from", "pct_to", "p_value"],
    "fact_sales": ["state_code", "year", "sales_usd"],
}


# ------------------------------------------------------------------ helpers
def engine_from_env():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / ".env")
    except ImportError:
        pass
    url = os.environ.get("DB_URL")
    if not url:
        sys.exit("Chýba DB_URL (pozri hlavičku skriptu).")
    kwargs = {"fast_executemany": True} if url.startswith("mssql") else {}
    return create_engine(url, **kwargs)


def read_csv(name: str) -> pd.DataFrame | None:
    path = CLEAN / f"{name}.csv"
    if not path.exists():
        return None
    df = pd.read_csv(path, dtype={"state_code": str, "period_id": str,
                                  "period_from": str, "period_to": str})
    if df.empty:
        return None
    missing = set(REQUIRED[name]) - set(df.columns)
    if missing:
        sys.exit(f"{path.name}: chýbajú stĺpce {sorted(missing)}")
    return df


def check(cond, msg: str, errors: list[str]):
    if not cond:
        errors.append(msg)


def regime(row, year: int) -> str:
    """Režim v danom roku podľa prvých rokov platnosti; najliberálnejší platný režim má prednosť."""
    def since(col):
        v = row.get(col)
        return pd.notna(v) and year >= int(v)
    if since("retail_open_year"):
        return "retail_market"
    if since("adult_use_legal_year"):
        return "possession_no_retail"
    if since("medical_year") or since("cbd_lowthc_year"):
        return "medical_cbd"
    return "prohibition"


# --------------------------------------------------------------- transforms
def build_tables() -> dict[str, pd.DataFrame]:
    t = {name: read_csv(name) for name in REQUIRED}
    errors: list[str] = []

    states = set(t["dim_state"]["state_code"])
    periods = set(t["dim_period"]["period_id"])

    for name, df in t.items():
        if df is None or "state_code" not in df.columns:
            continue
        bad = set(df["state_code"]) - states
        check(not bad, f"{name}: neznáme kódy štátov {sorted(bad)}", errors)

    pol = t["dim_state_policy"]
    if pol is not None:
        pol["is_czech_like"] = pol["is_czech_like"].fillna(0).astype(int)
        pol["policy_group"] = pol.apply(lambda r: regime(r, REFERENCE_YEAR), axis=1)
        t["fact_policy_year"] = pd.DataFrame(
            [{"state_code": r.state_code, "year": y, "regime": regime(r._asdict(), y)}
             for r in pol.itertuples(index=False) for y in POLICY_YEARS]
        )
        dup = pol["state_code"].duplicated()
        check(not dup.any(), f"dim_state_policy: duplicitné štáty {list(pol.loc[dup, 'state_code'])}", errors)

    use = t["fact_use"]
    if use is not None:
        if "measure" not in use.columns:
            use["measure"] = "mj_past_year"
        check(set(use["period_id"]) <= periods, f"fact_use: neznáme obdobia {sorted(set(use['period_id']) - periods)}", errors)
        check(set(use["age_group"]) <= AGE_GROUPS, f"fact_use: neznáme vekové skupiny {sorted(set(use['age_group']) - AGE_GROUPS)}", errors)
        check(use["estimate_pct"].between(0, 100).all(), "fact_use: estimate_pct mimo 0–100", errors)
        ci = use.dropna(subset=["ci_low_pct", "ci_high_pct"])
        bad_ci = ci[(ci.ci_low_pct > ci.estimate_pct) | (ci.estimate_pct > ci.ci_high_pct)]
        check(bad_ci.empty, f"fact_use: {len(bad_ci)} riadkov kde neplatí ci_low ≤ odhad ≤ ci_high", errors)
        dup = use.duplicated(["state_code", "period_id", "measure", "age_group"])
        check(not dup.any(), f"fact_use: {dup.sum()} duplicitných riadkov", errors)

    ch = t["fact_use_change"]
    if ch is not None:
        if "measure" not in ch.columns:
            ch["measure"] = "mj_past_year"
        used = set(ch["period_from"]) | set(ch["period_to"])
        check(used <= periods, f"fact_use_change: neznáme obdobia {sorted(used - periods)}", errors)

    sales = t["fact_sales"]
    if sales is not None:
        if "sales_type" not in sales.columns:
            sales["sales_type"] = "total"
        check((sales["sales_usd"] >= 0).all(), "fact_sales: záporné predaje", errors)

    if errors:
        sys.exit("Validácia zlyhala:\n  - " + "\n  - ".join(errors))
    return {k: v for k, v in t.items() if v is not None}


# ------------------------------------------------------------------- loading
def run_schema(engine):
    batches = [b.strip() for b in re.split(r"^\s*GO\s*$", SCHEMA.read_text(encoding="utf-8"), flags=re.M | re.I)]
    with engine.begin() as con:
        for b in filter(None, batches):
            con.exec_driver_sql(b)


def load(engine, tables: dict[str, pd.DataFrame]):
    with engine.begin() as con:
        for name in reversed(LOAD_ORDER):
            con.execute(text(f"DELETE FROM {name}"))
        for name in LOAD_ORDER:
            if name in tables:
                tables[name].to_sql(name, con, if_exists="append", index=False, chunksize=500)


def upload_raw():
    from azure.storage.blob import BlobServiceClient
    svc = BlobServiceClient.from_connection_string(os.environ["AZURE_STORAGE_CONNECTION_STRING"])
    container = svc.get_container_client(os.environ.get("BLOB_CONTAINER", "raw"))
    if not container.exists():
        container.create_container()
    files = [p for p in RAW.rglob("*") if p.is_file()]
    for p in files:
        with p.open("rb") as fh:
            container.upload_blob(p.relative_to(RAW).as_posix(), fh, overwrite=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--schema", action="store_true", help="vytvoriť tabuľky a pohľady")
    ap.add_argument("--upload-raw", action="store_true", help="nahrať data/raw do Blob Storage")
    ap.add_argument("--dry-run", action="store_true", help="iba validácia, bez zápisu")
    args = ap.parse_args()

    tables = build_tables()  # pri chybe skončí cez sys.exit
    if args.dry_run:
        return
    engine = engine_from_env()
    if args.schema:
        run_schema(engine)
    load(engine, tables)
    if args.upload_raw:
        upload_raw()


if __name__ == "__main__":
    main()
