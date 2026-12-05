# The Impact of Immigration on Housing Prices in Spain
### A territorial and temporal econometric analysis

🌐 **English** · [Español](README.es.md)

![tests](https://github.com/lromeronez16-maker/immigration-housing-prices-spain/actions/workflows/tests.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

> **Project status:** estimated with official data from INE, MIVAU and Eurostat for Spain's 52 provinces. The main model uses the Municipal Register (2003-2021, with economic controls) and the extension uses the Continuous Population Statistics (2003-2023).

---

## Introduction

Since the early 2000s, Spain has gone through two major immigration waves and two cycles of sharp housing price increases. The timing alone does not prove a causal link. Immigrants choose where to settle, and they tend to go where jobs are, which is also where housing demand rises for other reasons.

This project builds a **panel of Spain's 52 provinces** from official data (INE, MIVAU and Eurostat) and estimates the relationship between growth in the foreign-born population and growth in housing prices. It proceeds in several steps:

1. **Descriptive analysis** of how both variables evolve over time and are distributed across provinces.
2. **Pooled OLS** with economic controls.
3. **Fixed-effects panel** with province and year fixed effects, standard errors clustered by province, distributed lags and joint significance tests.
4. **Shift-share instrumental variables** (Card, 2001; González and Ortega, 2013) based on the historical distribution of each nationality across provinces, with an explicit discussion of their assumptions and risks.
5. **Robustness**: alternative definitions, excluding atypical provinces and outliers, sub-periods of the cycle, leave-one-province-out, multicollinearity and serial correlation.

The aim is to measure the size of the relationship and how far it can be read as causal, without starting from a predetermined conclusion.

## Research question

> To what extent is growth in the foreign-born population of a province associated with growth in its housing prices, and can that relationship be interpreted as a causal effect?

## Hypotheses

| | Hypothesis |
|---|---|
| **H1** | A net inflow of foreign-born residents equal to 1% of the provincial population is associated with annual price growth, conditional on fixed effects and controls. H0: β = 0 is tested two-sided, without assuming the sign in advance. |
| **H2** | The cumulative two-year effect exceeds the contemporaneous effect (slow supply adjustment). |
| **H3** | The effect is weaker where more housing is built, and may be offset by native outflows. |
| **H4** | OLS/FE do not identify the causal effect because immigrants choose their destination endogenously. The direction of the bias is ambiguous. |

Theory, transmission mechanisms and offsetting effects: [`docs/methodology.md`](docs/methodology.md) (in Spanish).

## Data

| Concept | Variable | Source | Level |
|---|---|---|---|
| Housing price | Appraised value of free-market housing (€/m²) | MIVAU, Ministry of Housing (VDP006_01) | Province, quarterly |
| Foreign-born population | Stock on 1 January | INE, Municipal Register (Padrón) | Province |
| Foreign nationals (by nationality) | Stock on 1 January | INE, Municipal Register (Padrón) | Province |
| Population by country of birth and nationality (extension) | Stock on 1 January, consistent series 2002-2026 | INE, Continuous Population Statistics (ECP, table 79278) | Province |
| GDP, population and area | GDP per capita (as a growth rate) and density (inhabitants/km², levels model only) | Eurostat | NUTS-3 → province |
| Unemployment rate | % of the labour force aged 16 and over (average of the 4 quarters) | INE, Labour Force Survey (EPA, table 65349) | Province |
| Household income | Mean net income per person (€), from 2015 | INE, Household Income Distribution Atlas (ADRH, table 53689) | Province |
| Completed dwellings | Completed free-market dwellings per 1,000 inhabitants, from 2008 | MIVAU (VDP005_01) | Province |
| Age structure | % of population aged 25-34 (descriptive only: starts in 2014) | Eurostat | NUTS-3 → province |
| 10-year interest rate | 10-year government bond yield (%) | Eurostat | Spain |

The project explicitly distinguishes between the **foreign-born population** (country of birth), **foreign nationals** (citizenship) and **net flows**; they are not treated as equivalent. Sources, download paths and unavailable data are documented in [`docs/data_sources.md`](docs/data_sources.md) (in Spanish).

### Harmonisation

- **Frequency:** the annual price is the average of the 4 quarters of the calendar year, and only years with all 4 quarters are kept. Robustness check: fourth-quarter price.
- **Reference dates:** the Register stock on 1 January of year t+1 is assigned to year t (end-of-year stock), so the year-t flow happens during the same calendar year as the prices.
- **Common period:** only years covered by all three sources are used, 1997-2021.
- **Data cleaning:** MIVAU zeros (unpublished quarters) are treated as missing; leaving them in produced spurious annual changes of up to ±138%.
- **Share vs. population size:** besides the flow scaled by initial population, the model is also estimated with the change in the foreign-born **share** (percentage points), which does not depend on population size.

## Methodology

**Main model (fixed-effects panel):**

$$100\,\Delta\ln P_{pt} = \beta \cdot \underbrace{100\,\frac{FB_{pt}-FB_{p,t-1}}{Pop_{p,t-1}}}_{\text{net foreign-born inflow}} + X_{pt}'\gamma + \mu_p + \tau_t + \varepsilon_{pt}$$

- β: percentage points of annual price growth associated with a net inflow equal to 1% of the population.
- μ<sub>p</sub>, τ<sub>t</sub>: province and year fixed effects. τ<sub>t</sub> absorbs interest rates, credit conditions and the national cycle.
- Standard errors clustered by province.

**Causal identification (2SLS):** the instrument is the predicted inflow

$$Z_{pt} = 100 \sum_n s_{n,p,t_0}\,\frac{\Delta N^{(-p)}_{n,t}}{Pop_{p,t-1}}$$

which combines each nationality's initial share in the province with its national growth excluding that province (leave-one-out). It is valid only if the initial geography of immigrant enclaves does not predict later price shocks through other channels. That assumption cannot be tested directly and is discussed in detail in the methodology.

## Results

> All figures come from `results/` and are generated automatically by `python -m src.run_pipeline`. Full sample: 52 provinces, 1997-2021. **Main model with economic controls**: GDP per capita growth (Eurostat) and change in the provincial unemployment rate (EPA), 2003-2021, 966 province-year observations. Standard errors clustered by province.

![National trends](results/figures/01_evolucion_nacional.png)

### Main results

| Specification | Sample | β | 95% CI | p |
|---|---|---|---|---|
| Pooled OLS (no fixed effects, no controls) | 1998-2021 | 5.49 | — | <0.001 |
| Province + year FE, no controls | 1998-2021 | 1.20 | 0.69 to 1.71 | <0.001 |
| Province + year FE, no controls, **same sample as main model** | 2003-2021 | 1.02 | 0.32 to 1.72 | 0.004 |
| **Province + year FE + economic controls (main)** | 2003-2021 | **1.12** | 0.43 to 1.80 | 0.001 |
| Main + completed dwellings (t−1) | 2009-2021 | 1.61 | 0.55 to 2.66 | 0.003 |
| Change in foreign-born share (pp) | 2003-2021 | 1.46 | 0.61 to 2.30 | <0.001 |
| Cumulative effect, lags 0-2 | 2003-2021 | 1.16 | 0.36 to 1.97 | 0.005 |
| Levels: ln price on % foreign-born | 2002-2021 | 0.004 | −0.011 to 0.020 | 0.58 |
| **2SLS shift-share** (first stage: 35.8) | 2003-2021 | **−0.18** | −1.43 to 1.07 | 0.77 |

β = percentage points of annual price growth associated with a net increase in foreign-born residents equal to 1% of the provincial population.

### Interpretation

Without fixed effects the coefficient is 5.49. Adding province and year fixed effects brings it down to 1.20. Most of the raw correlation comes from immigration and prices following the same national cycle (the boom up to 2007, the crisis and the recovery); only part of it reflects differences between provinces.

Economic controls barely change the result. Provincial EPA data start in 2002, so the model with controls covers 2003-2021. Over those same years the coefficient is 1.02 without controls and 1.12 with them, which means the drop from 1.20 in the full sample comes from the change of period. GDP per capita growth (+0.13) and the change in unemployment (−0.11) have the expected signs and are jointly significant (Wald, p = 0.005).

Completed dwellings are only available from 2008. In 2009-2021 the coefficient is 1.61 with and without this control, and the coefficient on completed dwellings (−0.03) is not significant. The higher β in that sample is due to the period: the association is stronger from 2014 onwards.

The result holds with other definitions and samples: 1.02 using foreign nationals, 1.11 with the fourth-quarter price, 1.08 without atypical provinces, 1.32 without outliers, and between 1.02 and 1.36 when provinces are dropped one at a time. Saiz (2007) finds a similar magnitude, around 1, for US cities.

By sub-period, the coefficient is not significant in the expansion (−0.24 in 2003-2007; p = 0.71) or in the 2008-2013 crisis (−0.20; p = 0.73), and it is significant in the recovery from 2014 (1.51; p = 0.001). In the model without controls, which includes 1998-2002, the expansion gave 0.60 (p = 0.06), so the result for that sub-period depends heavily on which years are available.

The instrumental-variables estimate does not support a causal reading. The instrument is relevant (first-stage statistic of 35.8), but the coefficient is −0.18 with a confidence interval from −1.43 to 1.07. Without controls over 1998-2021 it was 0.47 (p = 0.35). Such a large change between samples shows how imprecise this estimate is: these data do not show that immigration pushes up house prices at the provincial level, but a moderate effect cannot be ruled out either.

The cumulative two-year effect (1.16) is similar to the same-year effect (0.98 in the distributed-lag model) and the second lag is not significant (−0.31), so there is no sign that the relationship strengthens over time. Wooldridge's test detects serial correlation (p < 0.001), which is why standard errors are clustered by province. There is no multicollinearity problem (maximum VIF of 1.30).

### Extension to 2023 and household income

The Municipal Register series ends on 1 January 2022. To extend the period, the project uses the Continuous Population Statistics (ECP), a consistent series by province, nationality and country of birth since 2002. It also adds net income per person from the Household Income Distribution Atlas, available from 2015. Full results are in `results/tables/tabla_5_extension_ecp_renta.*` and in notebook 06.

| Specification (province + year FE) | Population source | Sample | β | 95% CI | p |
|---|---|---|---|---|---|
| Main, with controls | Register | 2003-2021 | 1.12 | 0.43 to 1.80 | 0.001 |
| Main, with controls, **same years** | ECP | 2003-2021 | 1.50 | 0.84 to 2.16 | <0.001 |
| **With controls, extended period** | ECP | 2003-2023 | **1.55** | 0.96 to 2.15 | <0.001 |
| With controls, 2020 onwards | ECP | 2020-2023 | 1.41 | 0.58 to 2.23 | 0.001 |
| Without income (same sample as with income) | ECP | 2016-2023 | 1.45 | 0.72 to 2.17 | <0.001 |
| With growth of net income per person | ECP | 2016-2023 | 1.52 | 0.81 to 2.24 | <0.001 |

Over the same years and with the same specification, the coefficient is 1.12 with the Register and 1.50 with the ECP. The two sources do not count the foreign-born population in the same way: in 2001 the Register recorded 8% more than the ECP, and in 2021 0.6% more, because many people who move away do not deregister and are removed later in batches. This noise in the flows biases the coefficient towards zero (classical measurement error), which could explain part of the gap, although this has not been tested directly.

With the ECP up to 2023 the coefficient is 1.55, and in 2020-2023, the years with the largest inflows in the series, 1.41 (p = 0.001). Adding the growth of net income per person does not reduce it (1.45 without income and 1.52 with it, in the same 2016-2023 sample), and the income coefficient (0.11) is not significant (p = 0.14).

This extension has three limitations. Eurostat's provincial GDP only goes up to 2023, so the models with controls end that year. The shift-share instrument cannot be extended, because the ECP does not publish individual nationalities by province. And income data are missing for some years in Araba/Álava (up to 2019), Navarre (up to 2020) and Gipuzkoa (2015) because of the regional (foral) tax systems.

![Coefficients by specification](results/figures/09_coeficientes_especificaciones.png)

| Output | Contents |
|---|---|
| `results/tables/tabla_1_mco.*` | Pooled OLS |
| `results/tables/tabla_2_panel.*` | Fixed effects, lags, share, levels |
| `results/tables/tabla_3_iv.*` | 2SLS, first stage, reduced form |
| `results/tables/tabla_4_robustez.*` | Comparison across specifications |
| `results/tables/tabla_5_extension_ecp_renta.*` | Extension with the ECP and household income |
| `results/tables/comparacion_padron_ecp.csv` | Level difference between the Register and the ECP, by year |
| `results/reports/resumen_resultados.md` | Report generated only from the estimates |

Tables, figures and the automatic report are in Spanish.

## Main conclusions

1. Provinces and years with larger inflows of foreign-born residents show faster growth in house prices: around 1.1 percentage points for each net inflow equal to 1% of the population, after accounting for the national cycle, GDP per capita growth and provincial unemployment. With the Continuous Population Statistics the figure rises to 1.5.
2. The result holds when completed dwellings and household income are taken into account, with both definitions of immigration and when provinces are excluded.
3. The correlation without fixed effects (5.49) is much larger because it mostly captures the economic cycle shared by all provinces.
4. The relationship changes with the cycle: it does not appear in the 2008-2013 crisis and is stronger from 2014, including 2020-2023.
5. The data do not allow the conclusion that the effect is causal. The shift-share estimate is not significant and varies widely across samples.
6. Still to do: replicating the model in R, the Power BI dashboard and the final report.

## Repository structure

```
├── data/              raw/ (originals + .meta.json) · processed/ · README.md
├── docs/              methodology.md · data_sources.md · literature_review.md
├── notebooks/         01 exploration → 05 robustness and causality → 06 ECP extension and income
├── results/           tables/ · figures/ · reports/
├── scripts/           build_notebooks.py
├── src/
│   ├── config.py               paths, provinces, NUTS codes
│   ├── data_collection.py      Eurostat / INE downloads + provenance
│   ├── official_sources.py     INE and MIVAU file readers, harmonisation
│   ├── data_cleaning.py        panel construction and validation
│   ├── descriptive_analysis.py
│   ├── econometric_models.py   OLS, FE, shift-share 2SLS, diagnostics, tables
│   ├── visualizations.py
│   ├── analysis.py             analysis stages and automatic report
│   ├── run_pipeline.py         full run
│   └── synthetic.py            SYNTHETIC data for tests/demo only
└── tests/             pytest
```

Code comments and the documentation in `docs/` are in Spanish.

## Reproducing the results

```bash
git clone https://github.com/lromeronez16-maker/immigration-housing-prices-spain.git
cd immigration-housing-prices-spain
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest -q                                   # tests

python -m src.data_collection               # downloads controls and extension data (Eurostat; INE: EPA, ECP, ADRH; MIVAU)
python -m src.run_pipeline --skip-download  # panel + models + tables + figures + report
```

The converted Register and price data are already in `data/raw/manual/`. The controls are downloaded by `python -m src.data_collection` (they are not version-controlled; each download leaves a `.meta.json` with URL, date and SHA-256). Without that step the pipeline still runs, but without controls.

- **Rebuilding from the original INE/MIVAU files:** save INE tables 03006 and 03005 and MIVAU file VDP006_01 in `data/raw/manual/originales/`, then run `python -m src.official_sources`.
- **Checking the code without real data:** run `python -m src.run_pipeline --demo`. It uses **synthetic data**, writes to `results/_demo/` (not version-controlled) and marks every output as not real.

## Key references

- Card, D. (2001). Immigrant inflows, native outflows, and the local labor market impacts of higher immigration. *Journal of Labor Economics*, 19(1), 22–64.
- Goldsmith-Pinkham, P., Sorkin, I. and Swift, H. (2020). Bartik instruments: What, when, why, and how. *American Economic Review*, 110(8), 2586–2624.
- González, L. and Ortega, F. (2013). Immigration and housing booms: Evidence from Spain. *Journal of Regional Science*, 53(1), 37–59.
- Sá, F. (2015). Immigration and house prices in the UK. *Economic Journal*, 125(587), 1393–1424.
- Saiz, A. (2007). Immigration and housing rents in American cities. *Journal of Urban Economics*, 61(2), 345–371.

Full list: [`docs/literature_review.md`](docs/literature_review.md).

## About the author

**Lorenzo** · Fourth-year Business Administration (ADE) student at the University of Castilla-La Mancha (Ciudad Real, Spain).

I am specialising in data analysis and quantitative methods, within the Economics and Quantitative Methods track, and plan to continue with a master's degree in economic data modelling and analysis. This project is part of my portfolio: building a panel from official data, harmonising different sources and estimating econometric models reproducibly in Python.

## License

Code released under the MIT License. The data belong to the agencies that produce them and are subject to their reuse terms.
