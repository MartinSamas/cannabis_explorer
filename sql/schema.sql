/* =====================================================================
   Cannabis Policy Explorer – schéma pre Azure SQL Database (T-SQL)
   Spustenie: python load_to_azure.py --schema   (alebo v Azure Query editore)
   Bloky sú oddelené riadkom GO.
   ===================================================================== */

/* ---------- Upratanie (views najprv, potom tabuľky od faktov) ---------- */
DROP VIEW IF EXISTS dbo.v_sales_vs_use;
DROP VIEW IF EXISTS dbo.v_sales;
DROP VIEW IF EXISTS dbo.v_significance;
DROP VIEW IF EXISTS dbo.v_gap;
DROP VIEW IF EXISTS dbo.v_market_exposure;
DROP VIEW IF EXISTS dbo.v_change_endpoints;
DROP VIEW IF EXISTS dbo.v_group_trend;
DROP VIEW IF EXISTS dbo.v_use;
DROP TABLE IF EXISTS dbo.fact_sales;
DROP TABLE IF EXISTS dbo.fact_use_change;
DROP TABLE IF EXISTS dbo.fact_use;
DROP TABLE IF EXISTS dbo.fact_population;
DROP TABLE IF EXISTS dbo.fact_policy_year;
DROP TABLE IF EXISTS dbo.dim_state_policy;
DROP TABLE IF EXISTS dbo.dim_period;
DROP TABLE IF EXISTS dbo.dim_state;
GO

/* ============================ DIMENZIE ============================ */

/* 50 štátov + DC + 'US' (národný odhad NSDUH) */
CREATE TABLE dbo.dim_state (
    state_code       CHAR(2)      NOT NULL PRIMARY KEY,
    state_name       NVARCHAR(60) NOT NULL,
    geo_type         VARCHAR(10)  NOT NULL CHECK (geo_type IN ('state', 'dc', 'national')),
    census_region    VARCHAR(20)  NULL,
    census_division  VARCHAR(30)  NULL
);

/* Dvojročné obdobia NSDUH SAE; survey_era oddeľuje metodický zlom 2021 */
CREATE TABLE dbo.dim_period (
    period_id   CHAR(9)     NOT NULL PRIMARY KEY,          -- napr. '2012-2013'
    start_year  SMALLINT    NOT NULL,
    end_year    SMALLINT    NOT NULL,
    survey_era  VARCHAR(8)  NOT NULL CHECK (survey_era IN ('pre2021', 'post2021')),
    sort_order  TINYINT     NOT NULL UNIQUE
);

/* Legislatíva – jeden riadok na štát. Roky = prvý rok platnosti.
   policy_group = skupina k referenčnému roku 2024 (odvodí loader). */
CREATE TABLE dbo.dim_state_policy (
    state_code            CHAR(2)       NOT NULL PRIMARY KEY REFERENCES dbo.dim_state(state_code),
    medical_year          SMALLINT      NULL,
    cbd_lowthc_year       SMALLINT      NULL,
    adult_use_legal_year  SMALLINT      NULL,   -- legálne držanie pre dospelých
    retail_open_year      SMALLINT      NULL,   -- otvorenie maloobchodného trhu
    policy_group          VARCHAR(25)   NOT NULL
        CHECK (policy_group IN ('retail_market', 'possession_no_retail', 'medical_cbd', 'prohibition')),
    is_czech_like         BIT           NOT NULL DEFAULT 0,   -- VA, DC: držanie bez trhu
    source_note           NVARCHAR(400) NULL
);

/* ============================== FAKTY ============================== */

/* Režim v každom roku (odvodené z dim_state_policy v Pythone) */
CREATE TABLE dbo.fact_policy_year (
    state_code  CHAR(2)     NOT NULL REFERENCES dbo.dim_state(state_code),
    [year]      SMALLINT    NOT NULL,
    regime      VARCHAR(25) NOT NULL
        CHECK (regime IN ('retail_market', 'possession_no_retail', 'medical_cbd', 'prohibition')),
    CONSTRAINT pk_fact_policy_year PRIMARY KEY (state_code, [year])
);

/* Populácia (US Census) – váhy a prepočet na obyvateľa */
CREATE TABLE dbo.fact_population (
    state_code  CHAR(2)  NOT NULL REFERENCES dbo.dim_state(state_code),
    [year]      SMALLINT NOT NULL,
    pop_total   INT      NOT NULL,
    pop_18plus  INT      NULL,
    CONSTRAINT pk_fact_population PRIMARY KEY (state_code, [year])
);

/* NSDUH SAE – odhad prevalencie + 95 % interval spoľahlivosti */
CREATE TABLE dbo.fact_use (
    state_code    CHAR(2)      NOT NULL REFERENCES dbo.dim_state(state_code),
    period_id     CHAR(9)      NOT NULL REFERENCES dbo.dim_period(period_id),
    measure       VARCHAR(30)  NOT NULL DEFAULT 'mj_past_year',
    age_group     VARCHAR(6)   NOT NULL CHECK (age_group IN ('12+', '12-17', '18-25', '26+', '18+')),
    estimate_pct  DECIMAL(5,2) NOT NULL,
    ci_low_pct    DECIMAL(5,2) NULL,
    ci_high_pct   DECIMAL(5,2) NULL,
    CONSTRAINT pk_fact_use PRIMARY KEY (state_code, period_id, measure, age_group)
);

/* NSDUH change tables – oficiálne p-hodnoty medzi dvoma obdobiami */
CREATE TABLE dbo.fact_use_change (
    state_code   CHAR(2)      NOT NULL REFERENCES dbo.dim_state(state_code),
    measure      VARCHAR(30)  NOT NULL DEFAULT 'mj_past_year',
    age_group    VARCHAR(6)   NOT NULL,
    period_from  CHAR(9)      NOT NULL REFERENCES dbo.dim_period(period_id),
    period_to    CHAR(9)      NOT NULL REFERENCES dbo.dim_period(period_id),
    pct_from     DECIMAL(5,2) NOT NULL,
    pct_to       DECIMAL(5,2) NOT NULL,
    p_value      DECIMAL(6,4) NULL,
    CONSTRAINT pk_fact_use_change PRIMARY KEY (state_code, measure, age_group, period_from, period_to)
);

/* Predaje kanabisu podľa štátnych regulátorov */
CREATE TABLE dbo.fact_sales (
    state_code  CHAR(2)        NOT NULL REFERENCES dbo.dim_state(state_code),
    [year]      SMALLINT       NOT NULL,
    sales_type  VARCHAR(12)    NOT NULL DEFAULT 'total' CHECK (sales_type IN ('adult_use', 'medical', 'total')),
    sales_usd   DECIMAL(15,2)  NOT NULL,
    coverage    VARCHAR(40)    NOT NULL DEFAULT 'calendar',   -- kalendárny rok / fiškálny rok / čiastočný rok
    source_url  NVARCHAR(400)  NULL,
    CONSTRAINT pk_fact_sales PRIMARY KEY (state_code, [year], sales_type)
);
GO

/* ============================== POHĽADY ============================== */

/* Základ pre Tableau: všetko o užívaní v jednom riadku */
CREATE OR ALTER VIEW dbo.v_use AS
SELECT  u.state_code, s.state_name, s.geo_type, s.census_region, s.census_division,
        u.measure, u.age_group,
        u.period_id, p.start_year, p.end_year, p.survey_era, p.sort_order,
        u.estimate_pct, u.ci_low_pct, u.ci_high_pct,
        sp.policy_group, sp.is_czech_like, sp.retail_open_year,
        py.regime AS regime_at_period,
        pop.pop_total, pop.pop_18plus
FROM dbo.fact_use u
JOIN dbo.dim_state  s ON s.state_code = u.state_code
JOIN dbo.dim_period p ON p.period_id  = u.period_id
LEFT JOIN dbo.dim_state_policy sp ON sp.state_code = u.state_code
LEFT JOIN dbo.fact_policy_year py ON py.state_code = u.state_code AND py.[year] = p.end_year
LEFT JOIN dbo.fact_population pop ON pop.state_code = u.state_code AND pop.[year] = p.end_year;
GO

/* Summary + Trends: populačne vážený priemer podľa regulačnej skupiny */
CREATE OR ALTER VIEW dbo.v_group_trend AS
SELECT  measure, age_group, period_id, end_year, survey_era, sort_order,
        policy_group,
        COUNT(*) AS n_states,
        SUM(CAST(estimate_pct AS FLOAT) * pop_18plus) / NULLIF(SUM(CAST(pop_18plus AS FLOAT)), 0) AS weighted_pct,
        AVG(CAST(estimate_pct AS FLOAT)) AS simple_mean_pct
FROM dbo.v_use
WHERE geo_type IN ('state', 'dc')
GROUP BY measure, age_group, period_id, end_year, survey_era, sort_order, policy_group;
GO

/* Zmena medzi prvým a posledným obdobím:
   'pre2021' a 'post2021' = porovnateľné éry, 'cross_break' = len popisne */
CREATE OR ALTER VIEW dbo.v_change_endpoints AS
WITH ends AS (
    SELECT state_code, measure, age_group, survey_era AS comparison,
           MIN(sort_order) AS first_ord, MAX(sort_order) AS last_ord
    FROM dbo.v_use
    GROUP BY state_code, measure, age_group, survey_era
    UNION ALL
    SELECT state_code, measure, age_group, 'cross_break',
           MIN(sort_order), MAX(sort_order)
    FROM dbo.v_use
    GROUP BY state_code, measure, age_group
)
SELECT  e.state_code, f.state_name, f.geo_type, f.census_region,
        e.measure, e.age_group, e.comparison,
        f.period_id AS period_from, l.period_id AS period_to,
        f.estimate_pct AS pct_from, l.estimate_pct AS pct_to,
        l.estimate_pct - f.estimate_pct AS change_pp,
        CASE WHEN l.ci_low_pct > f.ci_high_pct OR l.ci_high_pct < f.ci_low_pct
             THEN 1 ELSE 0 END AS ci_non_overlap,     -- konzervatívny test
        f.policy_group, f.is_czech_like, f.retail_open_year, l.pop_18plus
FROM ends e
JOIN dbo.v_use f ON f.state_code = e.state_code AND f.measure = e.measure
                AND f.age_group = e.age_group AND f.sort_order = e.first_ord
JOIN dbo.v_use l ON l.state_code = e.state_code AND l.measure = e.measure
                AND l.age_group = e.age_group AND l.sort_order = e.last_ord
WHERE e.first_ord < e.last_ord;
GO

/* Markets: dĺžka existencie trhu vs. zmena užívania; konvergencia = pct_from vs change_pp */
CREATE OR ALTER VIEW dbo.v_market_exposure AS
SELECT  c.*,
        CASE WHEN c.retail_open_year IS NULL OR c.retail_open_year > 2024 THEN NULL
             ELSE 2024 - c.retail_open_year END AS years_open_2024,   -- 2024 = posledný rok dát
        CASE WHEN c.retail_open_year IS NULL  THEN 'no retail'
             WHEN c.retail_open_year <= 2018 THEN 'opened <=2018'
             WHEN c.retail_open_year <= 2022 THEN 'opened 2019-2022'
             ELSE 'opened 2023+' END AS retail_cohort
FROM dbo.v_change_endpoints c
WHERE c.geo_type IN ('state', 'dc');
GO

/* Regions: rozdiel najvyššia – najnižšia miera a rozptyl v každom období */
CREATE OR ALTER VIEW dbo.v_gap AS
WITH r AS (
    SELECT v.*,
           ROW_NUMBER() OVER (PARTITION BY measure, age_group, period_id ORDER BY estimate_pct DESC) AS rn_hi,
           ROW_NUMBER() OVER (PARTITION BY measure, age_group, period_id ORDER BY estimate_pct ASC)  AS rn_lo
    FROM dbo.v_use v
    WHERE geo_type IN ('state', 'dc')
)
SELECT  measure, age_group, period_id,
        MIN(sort_order) AS sort_order, MIN(survey_era) AS survey_era,
        MAX(estimate_pct) AS max_pct, MIN(estimate_pct) AS min_pct,
        MAX(estimate_pct) - MIN(estimate_pct) AS gap_pp,
        STDEV(CAST(estimate_pct AS FLOAT)) AS sd_pct,
        STDEV(CAST(estimate_pct AS FLOAT)) / NULLIF(AVG(CAST(estimate_pct AS FLOAT)), 0) AS cv,
        MAX(CASE WHEN rn_hi = 1 THEN state_name END) AS top_state,
        MAX(CASE WHEN rn_lo = 1 THEN state_name END) AS bottom_state
FROM r
GROUP BY measure, age_group, period_id;
GO

/* Uncertainty: štatisticky významné zmeny podľa oficiálnych p-hodnôt SAMHSA */
CREATE OR ALTER VIEW dbo.v_significance AS
SELECT  ch.state_code, s.state_name, s.geo_type, ch.measure, ch.age_group,
        ch.period_from, ch.period_to, ch.pct_from, ch.pct_to,
        ch.pct_to - ch.pct_from AS change_pp, ch.p_value,
        CASE WHEN ch.p_value < 0.05 THEN 1 ELSE 0 END AS is_significant,
        CASE WHEN ch.p_value >= 0.05 OR ch.p_value IS NULL THEN 'no significant change'
             WHEN ch.pct_to > ch.pct_from THEN 'significant increase'
             ELSE 'significant decrease' END AS change_class,
        sp.policy_group, sp.is_czech_like
FROM dbo.fact_use_change ch
JOIN dbo.dim_state s ON s.state_code = ch.state_code
LEFT JOIN dbo.dim_state_policy sp ON sp.state_code = ch.state_code;
GO

/* Markets: predaje a predaje na obyvateľa.
   is_preferred = 1 označuje hodnotu pre mapu a porovnanie: 'total' (adult-use + medicínske), ak existuje, inak 'adult_use' */
CREATE OR ALTER VIEW dbo.v_sales AS
SELECT  f.state_code, s.state_name, f.[year], f.sales_type, f.sales_usd, f.coverage,
        CASE WHEN f.sales_type = 'total'
               OR NOT EXISTS (SELECT 1 FROM dbo.fact_sales t
                              WHERE t.state_code = f.state_code AND t.[year] = f.[year] AND t.sales_type = 'total')
             THEN 1 ELSE 0 END AS is_preferred,
        pop.pop_total,
        f.sales_usd / NULLIF(CAST(pop.pop_total AS FLOAT), 0) AS sales_per_capita_usd,
        sp.policy_group, sp.retail_open_year
FROM dbo.fact_sales f
JOIN dbo.dim_state s ON s.state_code = f.state_code
LEFT JOIN dbo.fact_population pop ON pop.state_code = f.state_code AND pop.[year] = f.[year]
LEFT JOIN dbo.dim_state_policy sp ON sp.state_code = f.state_code;
GO

/* Markets: prierezový pohľad predaje vs. užívanie (rok predaja = koncový rok obdobia) */
CREATE OR ALTER VIEW dbo.v_sales_vs_use AS
SELECT  u.state_code, u.state_name, u.measure, u.age_group, u.period_id,
        u.estimate_pct, u.policy_group,
        sa.[year] AS sales_year, sa.sales_type, sa.coverage, sa.sales_usd, sa.sales_per_capita_usd
FROM dbo.v_use u
JOIN dbo.v_sales sa ON sa.state_code = u.state_code AND sa.[year] = u.end_year AND sa.is_preferred = 1;
GO
