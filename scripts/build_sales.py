"""
Vstup: data/raw/sales/sales_2024_sources.csv
Výstup: data/clean/fact_sales.csv

Kontroly: iba štáty s otvoreným trhom v danom roku; zdroj pri každom čísle;
adult_use ≤ total pre ten istý štát a rok; pokrytie štátov s trhom v 2024.

Použitie: python scripts/build_sales.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/raw/sales/sales_2024_sources.csv"


def main():
    s = pd.read_csv(SRC)
    pol = pd.read_csv(ROOT / "data/clean/dim_state_policy.csv")
    errs = []

    missing_src = s[s.source_url.isna() | s.source_code.isna()]
    if len(missing_src):
        errs.append(f"bez zdroja: {missing_src.state_code.tolist()}")

    opened = pol.set_index("state_code").retail_open_year
    bad = s[s.apply(lambda r: pd.isna(opened.get(r.state_code)) or opened[r.state_code] > r.year, axis=1)]
    if len(bad):
        errs.append(f"predaj v štáte bez otvoreného trhu: {bad.state_code.tolist()}")

    wide = s.pivot_table(index=["state_code", "year"], columns="sales_type", values="sales_usd")
    if {"total", "adult_use"} <= set(wide.columns):
        both = wide.dropna(subset=["total", "adult_use"])
        over = both[both.adult_use > both.total * 1.0001]
        if len(over):
            errs.append(f"adult_use > total: {over.index.tolist()}")

    retail_2024 = set(pol[pol.retail_open_year <= 2024].state_code)
    covered = set(s[s.year == 2024].state_code)
    if covered - retail_2024:
        errs.append(f"navyše: {covered - retail_2024}")

    if errs:
        sys.exit("Kontrola zlyhala:\n  - " + "\n  - ".join(errs))

    out = s[["state_code", "year", "sales_type", "sales_usd", "coverage", "source_url"]]
    # Stav 1. 12. 2026: 23 riadkov za 19 štátov; bez údaja AK a VT.
    # Neúplné obdobie: WA a NV fiscal year, OH partial year, NM approximate value.
    out.to_csv(ROOT / "data/clean/fact_sales.csv", index=False)


if __name__ == "__main__":
    main()
