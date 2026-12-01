# Zdroje predajov kanabisu 2024 (stav 1. 12. 2026)

Cieľ: ročné legálne predaje 2024 pre všetky štáty s otvoreným adult-use trhom (21), podľa údajov štátnych regulátorov.
Vstup `sales_2024_sources.csv` spracuje `scripts/build_sales.py` do `data/clean/fact_sales.csv`.

## Typy údajov
- `total` = adult-use + medicínske predaje; `adult_use` = len predaje dospelým.
- V pohľade `v_sales` má každý štát jeden riadok s `is_preferred = 1`: `total`, ak existuje, inak `adult_use`.
- `coverage`: `calendar` = kalendárny rok 2024; výnimky sú označené (fiškálny rok, čiastočný rok, približná hodnota).

## Zdroje
| Kód | Zdroj (typ) | URL | Štáty |
|---|---|---|---|
| LA-DCR | Los Angeles Department of Cannabis Regulation – „2024 US Cannabis Sales“ (mestský úrad; tabuľka cituje štátnych regulátorov) | https://cannabis.lacity.gov/articles/2024-us-cannabis-sales | CA, MI, IL, MA, MO, CO, MD, WA, NJ, AZ (total) |
| CT-OLR | Connecticut General Assembly, Office of Legislative Research, Report 2025-R-0045, Table 5 (28. 2. 2025) | https://prdext3.cga.ct.gov/2025/rpt/pdf/2025-R-0045.pdf | CT, ME, MA, NJ, RI (adult-use) |
| MT DOR | Montana Department of Revenue – Cannabis Sales Reports (súčet 12 mesiacov 2024) | https://revenue.mt.gov/cannabis-sales-reports | MT |
| NV CCB/DoT | Nevada Cannabis Compliance Board + Dept. of Taxation, tlačová správa 12. 12. 2024 | https://ccb.nv.gov/wp-content/uploads/2024/12/CCB-DoT-Release-Annual-Cannabis-Taxable-Sales-Data-for-release.pdf | NV (fiškálny rok) |
| OLCC | Oregon Liquor and Cannabis Commission – 2025 Supply and Demand Legislative Report | https://www.oregonlegislature.gov/citizen_engagement/Reports/2025SupplyandDemand_Full%20Report_1-29-25.pdf | OR |
| NY OCM | NY Office of Cannabis Management – 2024 Market Report (29. 4. 2025) | https://cannabis.ny.gov/system/files/documents/2025/04/2024-ocm-market-report-release.pdf | NY |
| HAS-T1 | Nargis et al., Health Affairs Scholar 2025, Table 1 (odkaz na cannabis.illinois.gov) | https://cannabis.illinois.gov/research-and-data/sales-figures.html | IL (adult-use) |
| OH DCC | Ohio Division of Cannabis Control (cez Ohio Capital Journal / News5) | https://www.news5cleveland.com/news/state/ohio-recreational-marijuana-sales-topped-242-million-in-2024 | OH |
| NM CCD | NM Regulation & Licensing Dept., Cannabis Control Division (cez Marijuana Herald) | https://themarijuanaherald.com/?p=16524 | NM (približne) |

## Kontroly
- IL: 1 722,7 mil. (adult-use) + 285,1 mil. (medicínske) = 2 007,8 mil. ≈ LA-DCR 2 007,7 mil.
- MA, NJ: adult-use (CT-OLR) < total (LA-DCR) – konzistentné.
- ME: CT-OLR 243 916 018 vs. OCP 243 876 905 (rozdiel = drobné položky, napr. semená).
- Predaje na obyvateľa (Census 2024) sa zhodujú s CT-OLR: CT 54, RI 85, ME 174, MA (adult-use) 233 USD.
- MT: súčty 12 mesačných hodnôt DOR prepočítané skriptom.
- Skript overuje: zdroj pri každom čísle, predaj len v štátoch s otvoreným trhom, adult_use ≤ total.

## Obmedzenia
- **Chýba: Aljaška** (štát predaje nezverejňuje, daň je z hmotnosti) a **Vermont** (oficiálne ročné číslo sa nenašlo).
- **WA, NV**: fiškálny rok júl 2023 – jún 2024 (kalendárny rok štát nezverejnil v dostupnej forme).
- **OH**: len 6. 8. – 28. 12. 2024 (trh otvorený v auguste), na obyvateľa preto výrazne nižšie, v grafe označiť.
- **NM**: približná hodnota ~540 mil. zo sekundárneho zdroja citujúceho CCD (oficiálny dashboard nebolo možné načítať).
- **OH, NM**: sekundárne médiá citujúce štátneho regulátora – v dokumentácii uviesť ako také.
- Typ `total` vs. `adult_use` sa medzi štátmi líši; pri porovnaní uvádzať, ktorý typ je použitý.
