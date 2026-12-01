# Zdroje dát – NSDUH (SAMHSA)

**Ukazovateľ:** Marijuana Use in the Past Year, vek 18+, model-based state estimates (small area estimation), 50 štátov + DC + Total U.S.
**Vydavateľ:** Substance Abuse and Mental Health Services Administration (SAMHSA), Center for Behavioral Health Statistics and Quality.
**Licencia:** „This publication is in the public domain and may be reproduced or copied without permission from SAMHSA. Citation of the source is appreciated.“

## Odhady (percentá + 95 % interval) – čo stiahnuť
Na každej stránke: *State Prevalence Estimates* v %, stiahnuť Excel alebo ZIP s CSV table **Marijuana Use in the Past Year**.

| Obdobie | Oficiálna stránka |
|---|---|
| 2012–2013 | https://www.samhsa.gov/data/report/2012-2013-nsduh-state-estimates-substance-use-and-mental-disorders |
| 2013–2014 | https://www.samhsa.gov/data/report/2013-2014-nsduh-state-estimates-individual-excel-and-csv-files-outcome |
| 2014–2015 | https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/state-releases/2014-2015 |
| 2015–2016 | https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/state-releases/2015-2016 |
| 2016–2017 | https://www.samhsa.gov/data/report/2016-2017-nsduh-state-prevalence-estimates |
| 2017–2018 | https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/state-releases/2017-2018 |
| 2018–2019 | https://www.samhsa.gov/data/report/2018-2019-nsduh-state-prevalence-estimates |
| 2021–2022 | https://www.samhsa.gov/data/report/2021-2022-nsduh-state-prevalence-estimates |
| 2022–2023 | https://www.samhsa.gov/data/report/2022-2023-nsduh-state-prevalence-estimates |
| 2023–2024 | https://www.samhsa.gov/data/report/2023-2024-nsduh-state-prevalence-estimates |

Staršie vydania (2012–13, 2013–14) sú zhrnuté aj na: https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/state-releases/older

2019–2020 a 2020–2021 neexistujú / boli stiahnuté (metodický zlom, COVID). Odhady od 2021–2022 sa neporovnávajú so staršími.

## p-hodnoty zmien (stránka Uncertainty)
| Porovnanie | Oficiálna stránka |
|---|---|
| 2021–22 vs 2022–23 | https://www.samhsa.gov/data/report/comparison-2021-2022-and-2022-2023-nsduh-state-prevalence |
| 2022–23 vs 2023–24 | stránka vydania 2023–2024: https://www.samhsa.gov/data/data-we-collect/nsduh-national-survey-drug-use-and-health/state-releases/2023-2024 („report on recent changes“) |
| 2016–17 vs 2017–18 | https://www.samhsa.gov/data/report/comparison-2016-2017-and-2017-2018-nsduh-population-percentages-50-states-and-district |

## Overenie súboru data/raw/nsduh_mj_past_year_18plus.csv (1. 12. 2026)
- zhoduje sa na 2 desatinné miesta; 1 hodnota (Alaska 2012–13) sa líši o 0,01 len zaokrúhlením, v databáze je oficiálna hodnota,
- 95 % intervaly za 2023–24 sa zhodujú vo všetkých 51 riadkoch; za ostatné obdobia sú intervaly prevzaté zo súboru.

Použité oficiálne tabuľky (prepis v `data/raw/samhsa_official/`, zoznam URL v `SOURCES.txt`):

| Tabuľka | Obdobia | URL |
|---|---|---|
| Short-term change 2014 | 2012–13, 2013–14 + p | https://www.samhsa.gov/data/sites/default/files/NSDUHsaeShortTermCHG2014/NSDUHsaeShortTermCHG2014.htm |
| Short-term change 2016 | 2014–15, 2015–16 + p | https://www.samhsa.gov/data/sites/default/files/NSDUHsaeShortTermCHG2016/NSDUHsaeShortTermCHG2016.htm |
| Short-term change 2018 | 2016–17, 2017–18 + p | https://www.samhsa.gov/data/sites/default/files/reports/rpt23236/NSDUHsaeShortTermCHG2018/NSDUHsaeShortTermCHG2018.pdf |
| Short-term change 2019 | 2017–18, 2018–19 + p | https://www.samhsa.gov/data/sites/default/files/reports/rpt32806/2019NSDUHsaeShortTermCHG/2019NSDUHsaeShortTermCHG/2019NSDUHsaeShortTermCHG.htm |
| Change tables 2023 | 2021–22, 2022–23 + p | https://www.samhsa.gov/data/sites/default/files/reports/rpt56189/2023-nsduh-sae-change-tabs-meth/2023-nsduh-sae-change-tables.pdf |
| Change tables 2024 | 2022–23, 2023–24 + p | https://www.samhsa.gov/data/sites/default/files/reports/rpt56962/2024-nsduh-sae-change-meth-tabs/2024-nsduh-sae-change-tables.pdf |
| Prevalence 2023–24 | odhad + 95 % CI | https://www.samhsa.gov/data/sites/default/files/reports/rpt56957/2024-nsduh-sae-tables-percent-csvs/2024-nsduh-sae-tables-percent.pdf |

Pozn.: stránky SAMHSA nemusia byť dostupné z Česka (geoblokácia); z USA sú dostupné.

## Štatisticky významné zmeny (p < 0,05, oficiálne p-hodnoty), 51 štátov vrátane DC
| Porovnanie | Významná zmena | Nárast | Pokles |
|---|---|---|---|
| 2012–13 vs 2013–14 | 14 | 12 | 2 |
| 2014–15 vs 2015–16 | 8 | 6 | 2 |
| 2016–17 vs 2017–18 | 17 | 17 | 0 |
| 2017–18 vs 2018–19 | 18 | 18 | 0 |
| 2021–22 vs 2022–23 | 19 | 18 | 1 |
| 2022–23 vs 2023–24 | 16 | 11 | 5 |
