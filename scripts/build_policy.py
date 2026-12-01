"""
Vstup: data/raw/policy/state_policy_sources.csv
Výstup: data/clean/dim_state_policy.csv
Kontroly: úplnosť, poradie dátumov, súlad počtov s CDC (2/2024) a CBT (24 adult-use štátov).

Použitie: python scripts/build_policy.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/policy/state_policy_sources.csv"
OUT = ROOT / "data/clean/dim_state_policy.csv"
CZECH_LIKE = {"VA", "DC"}


def year(v):
    return pd.NA if pd.isna(v) or str(v).strip() == "" else int(str(v)[:4])


def check(cond, msg, errs):
    if not cond:
        errs.append(msg)


def main():
    src = pd.read_csv(SRC, dtype=str)
    states = pd.read_csv(ROOT / "data/clean/dim_state.csv")
    expected = set(states.query("geo_type != 'national'").state_code)
    errs = []

    check(set(src.state_code) == expected, f"chýbajúce/navyše: {expected ^ set(src.state_code)}", errs)
    check(not src.state_code.duplicated().any(), "duplicitné štáty", errs)

    out = pd.DataFrame({
        "state_code": src.state_code,
        "medical_year": src.medical_year.map(year),
        "cbd_lowthc_year": src.cbd_lowthc_year.map(year),
        "adult_use_legal_year": src.adult_use_effective.map(year),
        "retail_open_year": src.retail_first_sale.map(year),
        "is_czech_like": src.state_code.isin(CZECH_LIKE).astype(int),
    })
    out["source_note"] = src.apply(lambda r: "; ".join(
        f"{k}: {v}" for k, v in [
            ("med", f"{r.medical_year} {r.medical_source}" if pd.notna(r.medical_year) else None),
            ("cbd", f"{r.cbd_lowthc_year} {r.cbd_source}" if pd.notna(r.cbd_lowthc_year) else r.cbd_source),
            ("adult", f"{r.adult_use_effective} {r.adult_use_source}" if pd.notna(r.adult_use_effective) else None),
            ("retail", f"{r.retail_first_sale} {r.retail_source} (check: {r.retail_check})"
             if pd.notna(r.retail_first_sale) else r.retail_source),
            ("note", r.note),
        ] if isinstance(v, str) and v), axis=1)

    # každé vyplnené pole musí mať zdroj
    for col, scol in [("medical_year", "medical_source"), ("adult_use_effective", "adult_use_source"),
                      ("retail_first_sale", "retail_source")]:
        miss = src[src[col].notna() & src[scol].isna()].state_code.tolist()
        check(not miss, f"{col} bez zdroja: {miss}", errs)
    miss = src[src.retail_first_sale.notna() & src.retail_check.isna()].state_code.tolist()
    check(not miss, f"retail bez kontrolného zdroja: {miss}", errs)

    # logika dátumov
    bad = out[(out.retail_open_year.notna()) & (out.adult_use_legal_year.isna() |
              (out.retail_open_year < out.adult_use_legal_year))].state_code.tolist()
    check(not bad, f"predaj pred legalizáciou alebo bez nej: {bad}", errs)

    # súlad s CBT: 24 štátov s adult-use legalizáciou (+ DC)
    au = out[out.adult_use_legal_year.notna()]
    check(len(au[au.state_code != "DC"]) == 24, f"adult-use štátov {len(au) - 1}, CBT uvádza 24", errs)

    # súlad s CDC k februáru 2024 (zákony prijaté do 2023)
    med = out.medical_year.fillna(9999) <= 2023
    cbd = out.cbd_lowthc_year.fillna(9999) <= 2023
    adult = out.adult_use_legal_year.fillna(9999) <= 2023
    n_med_states = int((med & (out.state_code != "DC")).sum())
    n_med_only = int((med & ~adult & (out.state_code != "DC")).sum())
    n_cbd_only = int((~med & cbd).sum())
    none = sorted(out[~med & ~cbd & ~adult].state_code)
    check(n_med_states == 38 and med[out.state_code == "DC"].all(), f"CDC: 38+DC medicínskych, máme {n_med_states}", errs)
    check(n_med_only == 14, f"CDC: 14 len medicínskych, máme {n_med_only}", errs)
    check(n_cbd_only == 9, f"CDC: 9 len CBD, máme {n_cbd_only}", errs)
    check(none == ["ID", "KS", "NE"], f"CDC: bez programu ID, KS, NE; máme {none}", errs)

    if errs:
        sys.exit("Kontrola zlyhala:\n  - " + "\n  - ".join(errs))

    out.to_csv(OUT, index=False)


if __name__ == "__main__":
    main()
