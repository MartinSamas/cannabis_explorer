# Cannabis Policy Explorer – data layer

Data pipeline:

1. **Python** – cleaning a validácia zdrojových dát
2. **Azure Blob Storage** – raw files
3. **Azure SQL Database** – data model a SQL views
4. **Tableau Desktop Free Edition** – dashboard s live connection na databázu

## Project structure
```
sql/schema.sql          tables + views (T-SQL, Azure SQL)
load_to_azure.py        validácia CSV, výpočet regime po rokoch, load do DB, upload raw files do Blob
scripts/                cleaning skripty pre jednotlivé zdroje
data/raw/               zdrojové súbory (NSDUH, legislatíva, Census, sales)
data/clean/             vyčistené CSV pripravené na load
data/templates/         CSV headers, ktoré loader očakáva
```
`dim_state.csv` (50 štátov + DC + US) a `dim_period.csv` (2012–13 až 2018–19, 2021–22 až 2023–24) sú statické číselníky.

## Data preparation
```bash
python scripts/clean_nsduh.py       # NSDUH: fact_use.csv, fact_use_change.csv (kontrola proti tabuľkám SAMHSA)
python scripts/build_policy.py      # legislatíva: dim_state_policy.csv (kontrola proti CDC a CBT)
python scripts/build_population.py  # Census: fact_population.csv (kontrola súčtov)
python scripts/build_sales.py       # sales 2024: fact_sales.csv
```
Každý skript pri chybe skončí s popisom problému, pri úspechu nevypisuje nič.

Sources: `data/SOURCES.md` (NSDUH), `data/raw/policy/SOURCES.md` (legislatíva), `data/raw/census/SOURCES.md` (populácia),
`data/raw/sales/SOURCES.md` (sales). Prehľad všetkých kontrol: `data/DATA_STATUS.md`.

## Azure setup
1. V Azure portal otvorte **SQL databases**, zvoľte **Create** a v hornom banneri **Apply free offer** (32 GB, 100 000 vCore seconds mesačne zadarmo).
   Pri vytváraní servera nastavte **SQL authentication** (login a heslo).
2. V nastaveniach servera, časť **Networking**, pridajte cez *Add your client IPv4 address* IP adresu každého člena tímu.
   **Pred demom pridajte aj IP adresu siete v učebni** a po deme ju zmažte.
3. Vytvorte **Storage account**, v ňom container `raw` a v časti *Access keys* skopírujte connection string.
4. Skopírujte `.env.example` do `.env` a doplňte hodnoty. Súbor `.env` nikam neposielajte ani necommitujte.

## Run
```bash
pip install pandas sqlalchemy pyodbc python-dotenv azure-storage-blob
# + Microsoft ODBC Driver 18 for SQL Server

python load_to_azure.py --dry-run
# validácia, bez zápisu do DB

python load_to_azure.py --schema
# prvý run: vytvorí tables a views a nahrá dáta

python load_to_azure.py --upload-raw
# ďalšie runy: reload dát + upload raw files do Blob
```

## Tableau
V Tableau Desktop **Free Edition** (nie Public Edition) zvoľte **Connect**, potom **Azure SQL Database** a zadajte server, databázu a SQL login.
Dashboard stavajte nad views `v_*`, nie priamo nad tables:

| Figma page | Views |
|---|---|
| Summary, Trends | `v_use`, `v_group_trend`, `v_change_endpoints` |
| Markets | `v_market_exposure`, `v_sales` (filter `is_preferred = 1`), `v_sales_vs_use` |
| Regions | `v_gap`, `v_change_endpoints` (`pct_from` vs `change_pp` ukazuje convergence) |
| Uncertainty | `v_significance`, `v_change_endpoints.ci_non_overlap` |

## Data rules
- `policy_group` je regime v roku 2024, `fact_policy_year` obsahuje regime pre každý rok. Oboje počíta loader z rokov v `dim_state_policy`.
- `comparison = 'cross_break'` vo `v_change_endpoints` je len popisné porovnanie (metodický zlom NSDUH v roku 2021).
- Weights pre group averages sú `pop_18plus` v poslednom roku obdobia.
- `fact_sales.coverage` označuje výnimky z kalendárneho roka (fiscal year, partial year, approximate value).
