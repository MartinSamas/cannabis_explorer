# Zdroje populácie – U.S. Census Bureau, Population Estimates Program (stav 1. 12. 2026)

Licencia: dielo federálnej vlády USA – public domain (katalóg data.gov uvádza pre tieto súbory CC0 1.0).
Citácia: U.S. Census Bureau, Population Division, Annual Estimates of the Resident Population.

| Súbor v `data/raw/census/` | Oficiálna tabuľka | URL |
|---|---|---|
| `nst-est2019_totals_2012-2019.csv` | NST-EST2019-alldata (Vintage 2019), stĺpce POPESTIMATE2012–2019 | https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/national/totals/nst-est2019-alldata.csv |
| `nst-est2024_totals_2021-2024.csv` | NST-EST2024-ALLDATA (Vintage 2024), stĺpce POPESTIMATE2021–2024 | https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/state/totals/NST-EST2024-ALLDATA.csv |
| `scprc-est2018_18plus.csv` | SCPRC-EST2018-18+POP-RES (populácia 18+, 1. 7. 2018) | https://www2.census.gov/programs-surveys/popest/datasets/2010-2018/state/detail/SCPRC-EST2018-18+POP-RES.csv |
| `scprc-est2019_18plus.csv` | SCPRC-EST2019-18+POP-RES (1. 7. 2019) | https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/state/detail/SCPRC-EST2019-18+POP-RES.csv |
| `scprc-est2022_18plus.csv` | SCPRC-EST2022-18+POP (1. 7. 2022) – kópia tabuľky Census na webe štátu Havaj | https://files.hawaii.gov/dbedt/census/popestimate/2022/2022-state-pop/SCPRC-EST2022-18+POP.pdf |
| `scprc-est2023_18plus.csv` | SCPRC-EST2023-18+POP (1. 7. 2023) – kópia na webe štátu Havaj | https://files.hawaii.gov/dbedt/census/popestimate/2023/state-pop/SCPRC-EST2023-18+POP.pdf |
| `scprc-est2024_18plus.csv` | SCPRC-EST2024-18+POP (1. 7. 2024) – kópia na webe štátu Havaj | https://files.hawaii.gov/dbedt/census/popestimate/2024/state-pop/SCPRC-EST2024-18+POP.pdf |

Tabuľky 2022–2024 sú pôvodné PDF Census Bureau („Source: U.S. Census Bureau, Population Division“), ktoré zverejňuje
Hawaii DBEDT; originály sú na https://www.census.gov/data/tables/time-series/demo/popest/2020s-state-detail.html.

## Ako vznikol `data/clean/fact_population.csv` (`scripts/build_population.py`)
- `pop_total` = odhad k 1. júlu z NST (2012–2019 Vintage 2019, 2021–2024 Vintage 2024). Rok 2020 chýba zámerne (NSDUH ho nepoužíva).
- `pop_18plus` = `pop_total` × podiel 18+ z tabuľky SCPRC pre daný rok.
  **Aproximácia:** pre 2012–2017 sa použil podiel z 2018, pre 2021 podiel z 2022 (tabuľky 18+ za tieto roky neboli dostupné).
  Podiel 18+ sa medziročne mení o desatiny percentuálneho bodu, vplyv na váhy je zanedbateľný.

## Kontroly
1. V každej zo 7 tabuliek sa súčet 50 štátov + DC presne rovná riadku United States (oba stĺpce).
2. Celková populácia v SCPRC 2019 a 2024 sa presne zhoduje s NST 2019 a 2024 (rovnaká vintage).
3. Populačne vážený priemer užívania (váha `pop_18plus`) za 51 jurisdikcií sa v každom z 10 období zhoduje
   s oficiálnym národným odhadom NSDUH (Total U.S.) na 0,01–0,02 p. b.
