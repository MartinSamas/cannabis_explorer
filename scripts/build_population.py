"""
Vstup: US Census Bureau population estimates v data/raw/census/
Výstup: data/clean/fact_population.csv

pop_total:  NST-EST2019 (roky 2012–2019, Vintage 2019) a NST-EST2024 (2021–2024, Vintage 2024)
pop_18plus: pop_total × podiel 18+ zo SCPRC-EST<rok>-18+POP (tabuľka vydaná pre daný rok);
            pre 2012–2017 sa použije podiel z roku 2018, pre 2021 podiel z roku 2022 (aproximácia).

Kontroly: súčet 50 štátov + DC = United States v každej tabuľke a roku;
          SCPRC 2019 a 2024 má rovnaký celkový počet ako NST tej istej vintage.

Použitie: python scripts/build_population.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/census"
SHARE_FALLBACK = {2012: 2018, 2013: 2018, 2014: 2018, 2015: 2018, 2016: 2018, 2017: 2018, 2021: 2022}


def check_sum(df, cols, name, errs):
    states = df[df.NAME != "United States"]
    us = df[df.NAME == "United States"].iloc[0]
    for c in cols:
        diff = int(states[c].sum() - us[c])
        if diff != 0:
            errs.append(f"{name} {c}: súčet štátov − US = {diff}")


def main():
    errs = []
    codes = pd.read_csv(ROOT / "data/clean/dim_state.csv").set_index("state_name").state_code

    tot = []
    for f, years in [("nst-est2019_totals_2012-2019.csv", range(2012, 2020)),
                     ("nst-est2024_totals_2021-2024.csv", range(2021, 2025))]:
        d = pd.read_csv(RAW / f)
        cols = [f"POPESTIMATE{y}" for y in years]
        check_sum(d, cols, f, errs)
        tot.append(d.melt("NAME", cols, "year", "pop_total").assign(year=lambda x: x.year.str[-4:].astype(int)))
    tot = pd.concat(tot)

    shares = {}
    for y in (2018, 2019, 2022, 2023, 2024):
        d = pd.read_csv(RAW / f"scprc-est{y}_18plus.csv")
        check_sum(d, ["total", "pop18plus"], f"scprc-est{y}", errs)
        shares[y] = d.assign(share=d.pop18plus / d.total).set_index("NAME").share
        if y in (2019, 2024):  # rovnaká vintage ako NST, celkové počty sa preto musia zhodovať
            nst = tot[tot.year == y].set_index("NAME").pop_total
            bad = (d.set_index("NAME").total - nst).abs()
            if bad.max() > 0:
                errs.append(f"SCPRC {y} vs NST {y}: rozdiel pri {list(bad[bad > 0].index)}")

    if errs:
        sys.exit("Kontrola zlyhala:\n  - " + "\n  - ".join(errs))

    tot["share_year"] = tot.year.map(lambda y: SHARE_FALLBACK.get(y, y))
    tot["share"] = tot.apply(lambda r: shares[r.share_year][r.NAME], axis=1)
    tot["pop_18plus"] = (tot.pop_total * tot.share).round().astype(int)
    tot["state_code"] = tot.NAME.replace({"United States": "United States"}).map(
        lambda n: "US" if n == "United States" else codes[n])

    out = tot[["state_code", "year", "pop_total", "pop_18plus"]].sort_values(["state_code", "year"])
    out.to_csv(ROOT / "data/clean/fact_population.csv", index=False)


if __name__ == "__main__":
    main()
