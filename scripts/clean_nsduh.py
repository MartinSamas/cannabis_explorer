"""
NSDUH SAE: výstup data/clean/fact_use.csv a data/clean/fact_use_change.csv

1. data/raw/nsduh_mj_past_year_18plus.csv  (long CSV: outcome, age_group, year_pair, state, estimate, ci_lower, ci_upper)
   obsahuje odhady + 95 % intervaly pre 50 štátov + DC (hodnoty overené proti oficiálnym tabuľkám SAMHSA)
2. data/raw/samhsa_official/chg_*.csv      (prepis oficiálnych tabuliek zmien SAMHSA, zdroje v SOURCES.txt)
   obsahuje p-hodnoty zmien medzi susednými obdobiami + národný odhad (Total U.S.)
   data/raw/samhsa_official/pct_*.csv      obsahuje intervaly pre Total U.S., kde sú k dispozícii

Použitie: python scripts/clean_nsduh.py
"""
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
OFFICIAL = RAW / "samhsa_official"
CLEAN = ROOT / "data/clean"

OUTCOMES = {"Marijuana Use in Past Year": "mj_past_year", "Marijuana Use in the Past Year": "mj_past_year"}
AGES = {"18 or Older": "18+", "12 or Older": "12+", "12 to 17": "12-17", "18 to 25": "18-25", "26 or Older": "26+"}
REGIONS = {"Northeast", "Midwest", "South", "West"}


def pct(x) -> float:
    """Podiel na percentá, zaokrúhlenie half up ako v tabuľkách SAMHSA (0.12525 dá 12.53)."""
    return float((Decimal(str(x)) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def period_id(pair: str) -> str:
    """Prevod '2012-13' na '2012-2013'."""
    a, b = pair.strip().split("-")
    return f"{a}-{a[:2] + b if len(b) == 2 else b}"


def name_to_code(names: pd.Series, states: pd.DataFrame) -> pd.Series:
    lookup = dict(zip(states.state_name, states.state_code)) | {"Total U.S.": "US"}
    codes = names.str.strip().map(lookup)
    if codes.isna().any():
        sys.exit(f"Neznáme názvy: {sorted(names[codes.isna()].unique())}")
    return codes


def main():
    states = pd.read_csv(CLEAN / "dim_state.csv")
    periods = set(pd.read_csv(CLEAN / "dim_period.csv")["period_id"])

    # --- 1. odhady pre štáty ---
    raw = pd.read_csv(RAW / "nsduh_mj_past_year_18plus.csv")
    use = pd.DataFrame({
        "state_code": name_to_code(raw["state"], states),
        "period_id": raw["year_pair"].map(period_id),
        "measure": raw["outcome"].map(OUTCOMES),
        "age_group": raw["age_group"].map(AGES),
        "estimate_pct": raw["estimate"].map(pct),
        "ci_low_pct": raw["ci_lower"].map(pct),
        "ci_high_pct": raw["ci_upper"].map(pct),
    })
    if use[["measure", "age_group"]].isna().any().any():
        sys.exit("Neznámy ukazovateľ alebo veková skupina.")

    # --- 2. oficiálne tabuľky zmien: p-hodnoty + Total U.S. ---
    changes, national = [], {}
    for f in sorted(OFFICIAL.glob("chg_*.csv")):
        p_from, p_to = re.findall(r"\d{4}-\d{4}", f.name)
        d = pd.read_csv(f)
        d = d[~d.state.isin(REGIONS)]
        d["state_code"] = name_to_code(d.state, states)
        changes.append(pd.DataFrame({
            "state_code": d.state_code, "measure": "mj_past_year", "age_group": "18+",
            "period_from": p_from, "period_to": p_to,
            "pct_from": d.p1, "pct_to": d.p2, "p_value": d.pval,
        }))
        us = d[d.state_code == "US"].iloc[0]
        national[p_from], national[p_to] = us.p1, us.p2
    change = pd.concat(changes, ignore_index=True)

    ci_us = {}
    for f in OFFICIAL.glob("pct_*.csv"):
        per = re.search(r"\d{4}-\d{4}", f.name).group()
        row = pd.read_csv(f).query("state == 'Total U.S.'").iloc[0]
        ci_us[per] = (row.lo, row.hi)
    us_rows = pd.DataFrame([{
        "state_code": "US", "period_id": per, "measure": "mj_past_year", "age_group": "18+",
        "estimate_pct": est, "ci_low_pct": ci_us.get(per, (None, None))[0],
        "ci_high_pct": ci_us.get(per, (None, None))[1],
    } for per, est in national.items()])
    use = pd.concat([use, us_rows], ignore_index=True)

    # --- kontrola: odhady v CSV == odhady v oficiálnych tabuľkách ---
    off = pd.concat([
        change[["state_code", "period_from", "pct_from"]].set_axis(["state_code", "period_id", "official"], axis=1),
        change[["state_code", "period_to", "pct_to"]].set_axis(["state_code", "period_id", "official"], axis=1),
    ]).drop_duplicates(["state_code", "period_id"])
    cmp = use.merge(off, on=["state_code", "period_id"], how="left")
    # CSV má hodnoty už zaokrúhlené na 6 des. miest, rozdiel do 0,01 p. b. je preto len zaokrúhlenie
    diff = cmp[(cmp.estimate_pct - cmp.official).abs() > 0.0101]
    if len(diff):
        sys.exit(f"Odhady sa líšia od oficiálnych tabuliek:\n{diff.to_string()}")
    if cmp.official.isna().any():
        sys.exit(f"Bez oficiálnej hodnoty: {cmp[cmp.official.isna()][['state_code', 'period_id']].values.tolist()}")
    # publikovaná hodnota SAMHSA má prednosť (stav 1. 12. 2026: 520/520 overených, 1 rozdiel 0,01 pri AK 2012-13)
    cmp["estimate_pct"] = cmp.official.fillna(cmp.estimate_pct)
    use = cmp.drop(columns="official")

    bad = set(use.period_id) - periods
    if bad:
        sys.exit(f"Neznáme obdobia: {sorted(bad)}")

    use = use.sort_values(["measure", "age_group", "period_id", "state_code"])
    use.to_csv(CLEAN / "fact_use.csv", index=False)
    change.to_csv(CLEAN / "fact_use_change.csv", index=False)


if __name__ == "__main__":
    main()
