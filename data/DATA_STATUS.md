# Stav dát a overení (1. 12. 2026)

| Dataset | Tabuľka v DB | Zdroj | Oficiálnosť | Ako overené | Známe obmedzenia |
|---|---|---|---|---|---|
| Užívanie kanabisu 18+ (NSDUH) | `fact_use` (520) | SAMHSA – state prevalence estimates | vládny (public domain) | všetkých 510 štátnych odhadov = oficiálne tabuľky zmien SAMHSA (1 rozdiel 0,01 zo zaokrúhlenia, použitá oficiálna hodnota); intervaly 2022–23 a 2023–24 = oficiálne tabuľky (102/102) | intervaly pred 2021 prevzaté z pôvodného súboru (neoverené priamo, odhady z neho sedia všetky); US interval len 2022–23, 2023–24 |
| p-hodnoty zmien | `fact_use_change` (312) | SAMHSA – short-term change tables | vládny | prekrývajúce sa tabuľky sa navzájom zhodujú | 6 porovnaní susedných období |
| Legislatíva | `dim_state_policy` (51), `fact_policy_year` | MPP, NCSL + štátne úrady (DC, MD, MN), NORML | zmiešané: NCSL a MPP sú neštátne trackery; časť dátumov zo štátnych webov | počty skupín = CDC (vládny, 2/2024); roky otvorenia trhu = Cannabis Business Times (20 štátov) + štátne zdroje (DE, MN, OH) | Kansas a Nebraska – rozhodnutia popísané v `raw/policy/SOURCES.md` |
| Populácia | `fact_population` (624) | U.S. Census Bureau – Population Estimates | vládny (public domain) | súčet štátov = USA vo všetkých 7 tabuľkách; vážený priemer užívania = národný odhad NSDUH (±0,02 p. b.) | 18+ pre 2012–2017 a 2021 aproximované podielom z 2018/2022 |
| Predaje 2024 | `fact_sales` (23) | štátni regulátori cez LA DCR a CT OLR (vládne súhrny) + priamo MT DOR, NV CCB, OLCC, NY OCM | prevažne vládne; OH a NM cez médiá citujúce regulátora | krížové kontroly IL, MA, NJ, ME; na obyvateľa = CT OLR | chýba AK, VT; WA a NV fiškálny rok; OH čiastočný rok; NM približne |

Číselníky: `dim_state` (Census regióny), `dim_period` (obdobia NSDUH) – odvodené z oficiálnych definícií.

Kontroly v `scripts/`
