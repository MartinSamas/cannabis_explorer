# Zdroje legislatívy (stav overený 1. 12. 2026)

Skratky v `state_policy_sources.csv`:

| Kód | Zdroj | URL | Čo z neho je |
|---|---|---|---|
| MPP-MED | Marijuana Policy Project: Key Aspects of State and D.C. Medical Cannabis Laws (máj 2026) | https://www.mpp.org/assets/pdf/issues/medical-marijuana/key-aspects-of-state-and-dc-mmj-law-may2026.pdf | `medical_year` – stĺpec „State and Year“ (rok prijatia zákona/iniciatívy) |
| NCSL-T2 | NCSL: State Medical Cannabis Laws, Table 2 – Limited Access (low THC / high CBD) | https://www.ncsl.org/health/state-medical-cannabis-laws | `cbd_lowthc_year` – rok prijatia, číslo zákona v zátvorke |
| MPP-AU | Marijuana Policy Project: Review of State Laws to Regulate Marijuana | https://www.mpp.org/issues/legalization/review-of-state-laws-to-regulate-marijuana/ | `adult_use_effective`, `retail_first_sale` |
| DC-OAG | D.C. Office of the Attorney General – FAQ k Initiative 71 | https://oag.dc.gov/about-oag/laws-legal-opinions/information-districts-marijuana-laws | DC: legalizácia držania od 26. 2. 2015 |
| MPP-I71 | MPP: Summary of D.C.'s Initiative 71 | https://mpp.org/states/district-of-columbia/summary-of-d-c-s-initiative-71 | DC: predaj zostáva zakázaný |
| MD-MCA | Maryland Cannabis Administration – FAQ | https://cannabis.maryland.gov/Pages/cannabisfaq.aspx | MD: držanie legálne od 1. 7. 2023 |
| MN-OCM | Minnesota Office of Cannabis Management – Adult-Use Cannabis | https://mn.gov/ocm/consumers/adult-use/ | MN: legalizácia od 1. 8. 2023 |
| MN-OCM-2025 | MN OCM tlačová správa (16. 9. 2025) | https://mn.gov/ocm/media/news-releases/?id=1202-705993 | MN: začiatok predaja v štátom licencovaných obchodoch |
| NORML-2023 | NORML 2023 Legislative Report | https://norml.org/2023-legislative-report/ | OH: Issue 2 účinná od 7. 12. 2023 |

## Kontrolné (druhé) zdroje – stĺpec `retail_check`
| Kód | Zdroj | URL |
|---|---|---|
| CBT | Cannabis Business Times: When and How 24 States Legalized Adult-Use Cannabis | https://www.cannabisbusinesstimes.com/us-states/news/15687266/when-and-how-24-states-legalized-adultuse-cannabis-in-the-us-a-timeline-with-current-tax-rates |
| Rockefeller | Rockefeller Institute: Adult-Use Marijuana Legalization to Sales | https://www.rockinst.org/blog/adult-use-marijuana-legalization-to-sales-three-factors-that-impact-speed-of-implementation/ |
| Ohio House | Ohio House – Adult Use Sales Commence in Ohio | https://www.ohiohouse.gov/members/jamie-callender/news/adult-use-sales-commence-in-ohio-121466 |
| CDC | CDC: State Medical Cannabis Laws (as of Feb 2024) | https://www.cdc.gov/cannabis/about/state-medical-cannabis-laws.html |
| APIS/PMC | Effective dates of recreational laws (APIS, cit. v PMC8237244, Table 2) | https://pmc.ncbi.nlm.nih.gov/articles/PMC8237244/table/T2 |

## Definície
- `medical_year` = rok prijatia komplexného medicínskeho zákona (nie spustenia programu).
- `cbd_lowthc_year` = rok prijatia zákona o produktoch s nízkym THC / vysokým CBD.
- `adult_use_legal_year` = rok **účinnosti** legalizácie držania pre dospelých (nie rok hlasovania).
- `retail_open_year` = rok prvého legálneho predaja dospelým v štátom licencovaných obchodoch.
- Režim v danom roku: retail_market > possession_no_retail > medical_cbd > prohibition (rok ≥ rok účinnosti).

## Rozhodnutia pri kódovaní
- **Kansas**: NCSL ho uvádza v Table 2 (SB 28, 2019), ide však len o obhajobu pred súdom pri CBD oleji; CDC ho k 2/2024 radí medzi štáty bez programu, preto je kódovaný ako zákaz (zhoduje sa s výskumnými otázkami tímu).
- **Nebraska**: medicínska iniciatíva schválená v novembri 2024, pri referenčnom roku 2024 preto patrí do `medical_cbd`. Ak má byť v skupine „úplný zákaz“ pre obdobie 2023–24, treba zmeniť `medical_year` na 2025 alebo referenčný rok.
- **Mississippi**: iniciatíva 65 (2020) zrušená súdom, použitý rok 2022 (zákon).
- **Nevada**: MPP uvádza „1998 and 2000“, použitý rok 2000 (druhé schválenie ústavnej zmeny).
- **South Dakota**: adult-use Amendment A (2020) zrušený súdom, štát je len medicínsky.
- **Virginia**: rok CBD zákona HB 1445 NCSL neuvádza, pole je prázdne (týka sa len rokov 2015–2019).
- **Minnesota**: kmeňové obchody od 8/2023 sa nepočítajú; štátne licencované od 16. 9. 2025.

## Kontrola proti CDC (stav február 2024)
CDC: 38 štátov + DC s komplexným medicínskym programom, z toho 14 len medicínske; 9 štátov len CBD/nízke THC; bez programu ID, KS, NE.
Tabuľka (stav k 2/2024) dáva rovnaké počty – kontrolu robí `scripts/build_policy.py`.
