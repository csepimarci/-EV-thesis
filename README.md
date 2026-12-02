<p align="center">
  <img src="output/figures/banner.png" alt="The effects of ending EV subsidies: Germany vs Austria" width="100%">
</p>

<h1 align="center">The Effects of Ending EV Subsidies</h1>
<p align="center"><b>Evidence from the German <i>Umweltbonus</i></b> · BSc thesis in International Business Economics, ELTE Faculty of Economics (2026)</p>

<p align="center">
  <img src="https://img.shields.io/badge/method-difference--in--differences-2a78d6" alt="method">
  <img src="https://img.shields.io/badge/robustness-synthetic%20DiD%20%C2%B7%20placebos-1baf7a" alt="robustness">
  <img src="https://img.shields.io/badge/R-fixest%20%C2%B7%20synthdid-276DC3?logo=r&logoColor=white" alt="R">
  <img src="https://img.shields.io/badge/Python-pandas%20%C2%B7%20matplotlib-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/status-PW1%20done%20%C2%B7%20PW2%20in%20progress-eb6834" alt="status">
</p>

---

Germany spent about **€10.2 billion** on the *Umweltbonus*, a purchase grant that helped put about 2.2 million electric cars on the road between 2016 and 2023. Then a Constitutional Court budget ruling forced the government to end it **with one day's notice, on 17 December 2023**.

The abrupt end works as a **natural experiment**. This project asks:

> **Did ending the grant reduce the battery-electric (BEV) share of new cars in Germany, compared with what would have happened if the grant had continued?**

A simple before-and-after comparison cannot answer this. German BEV registrations fell 27% in 2024 and then hit a record in 2025 with no grant at all. So the project builds a **counterfactual** from **Austria**. Austria's BEV share was within 0.01 percentage points of Germany's in 2022, and its grant stayed unchanged until February 2025.

## Headline results

| | |
|---|---|
| **Pre-period fit** | Jan–Oct 2022 BEV share: Germany **14.74%**, Austria **14.75%**, correlation **0.89**, no trend in the gap |
| **Main estimate** | After the grant ended, Germany's BEV share fell **4.14 percentage points** behind Austria in 2024 (HAC 95% CI −5.1 to −3.2) |
| **Persistence** | The gap narrowed to **−2.18 pp** in 2025, so part of the drop was temporary |
| **Robustness** | The sign is negative in **every** specification (other timings, seasonality, 8 alternative comparison countries, synthetic DiD). The size ranges from about −2 to −21 pp depending on the comparison |
| **Placebo** | A fake policy end in June 2022 gives −0.83 pp (not significant). Germany's estimate is the most negative of 9 units in an in-space placebo (one-sided rank p = 0.11) |
| **Side analysis** | 49,252 Munich accidents, 3,373 where a car hit a pedestrian, 36% of them at twilight or in darkness |

> [!NOTE]
> The estimates are **preliminary**. They come from the current design (Project Work 2 stage) and have not yet been reviewed with the supervisor, so they are not reported in the thesis text yet. Everything here can be reproduced from the data in this repository.

---

## 1 · Research design

<img src="output/figures/fig0_design.png" alt="Research design timeline" width="100%">

The grant was withdrawn in **three steps**. Each step was preceded by a buying rush, which would contaminate any estimate that uses those months. The design therefore:

- uses **Jan–Oct 2022** (full grant) as the **pre-period**
- **leaves out** Nov 2022 – Dec 2023, the months with announcements, cuts and pull-forward buying
- uses **2024** (no grant at all) as the **post-period**
- reports **2025** only as an extension, because Austria ended its own bonus in February 2025

With country fixed effects α<sub>c</sub> and month fixed effects λ<sub>t</sub>, β measures how much the German share changed relative to Austria. EU-wide shocks, such as the 2025 CO₂ targets and seasonality, are absorbed by λ<sub>t</sub>.

## 2 · What happened in the data

<img src="output/figures/fig1_germany_grant.png" alt="German BEV share and the grant" width="100%">

Each grant cut produced a visible **pull-forward spike** (Dec 2022: 33.2%; Aug 2023: 31.7%) followed by a crash. After the programme ended, the BEV share dropped to **10.5% in January 2024**.

<img src="output/figures/fig2_germany_vs_austria.png" alt="Germany vs Austria" width="100%">

<img src="output/figures/fig3_gap_did.png" alt="Gap Germany minus Austria" width="100%">

The gap chart *is* the difference-in-differences: the average gap is **−0.01 pp** before the cuts, **−4.14 pp** in 2024 and **−2.18 pp** in 2025. With two units and month fixed effects, the regression coefficient equals the change in this average gap exactly. The script asserts this numerically.

## 3 · Why Austria? A documented country screening

Ten other European countries were screened on three questions:

1. Did the country's BEV share fit Germany's in 2022?
2. Did its own policy stay stable in 2022–2024?
3. Are its registrations spread evenly over the year?

<img src="output/figures/fig4_candidate_countries.png" alt="Small multiples of candidate countries" width="100%">

<img src="output/figures/fig5_screening_scorecard.png" alt="Screening scorecard" width="100%">

| Role | Countries | Reason |
|---|---|---|
| **Main comparison** | Austria | Same level, no trend in the gap, r = 0.89; private bonus of €5,000 unchanged until Feb 2025 |
| **Robustness** | Netherlands, Spain, Finland, Portugal, Czechia | No policy break around Dec 2023, but a weaker fit in level or trend |
| **Extended pool** | France, Italy, Belgium | Good fit, but they changed their own incentives during 2024 |
| **Excluded** | Denmark, Ireland | Denmark: near-full electrification with tax relief shrinking every January. Ireland: registrations bunch in January and July |

## 4 · Robustness (preliminary)

<img src="output/figures/fig8_robustness.png" alt="Robustness forest plot" width="100%">

**Reading this honestly:**

- A shorter transition window or dropping December and January barely moves the main estimate (−3.9 to −4.1 pp). Moving the post-period to 2025 halves it, which suggests part of the fall reversed.
- Using a fast-growing market as the comparison (Netherlands, Finland, Belgium) inflates the effect. Those markets were already pulling away from Germany before the grant ended, which is exactly why they are not the main comparison.
- With the same six-country donor pool, the synthetic control gives Austria **53%** of the weight. Synthetic DiD estimates **−8.5 pp**, with a wide placebo interval.
- With a single treated country, conventional clustered standard errors are not reliable (Bertrand, Duflo & Mullainathan 2004; Conley & Taber 2011). Inference therefore combines HAC errors on the gap series with **placebo tests in time and space**.

## 5 · Side analysis: quiet cars and pedestrians in Munich

EVs are quiet at low speed, so pedestrians may not hear them, especially at night. The side analysis uses every police-recorded injury accident in Munich from 2016 to 2025 (Unfallatlas) and builds mutually exclusive groups based on who collided with whom.

<img src="output/figures/fig7_munich_sample.png" alt="Munich accident sample" width="100%">

<img src="output/figures/fig6_munich_accidents.png" alt="Munich accidents indexed and darkness share" width="100%">

Car–pedestrian accidents are still **about 19% below** their 2016–2019 level. Their share at twilight or in darkness has stayed around **36%**. One important limitation: since July 2021, every new EV has had to emit an artificial warning sound (AVAS). So the end of the subsidy did **not** add silent cars to the road, and these results are **exploratory**.

---

## Repository structure

```
├── code/
│   ├── 01_munich_accidents.R    # Unfallatlas → Munich accident panel (needs the raw files)
│   ├── 02_did_analysis.R        # DiD, robustness, synthetic DiD, placebos → output/tables
│   └── 03_figures.py            # every figure in this README, rebuilt from the data
├── data/
│   ├── acea_panel_monthly.csv   # 12 countries × 48 months, hand-collected from ACEA releases
│   ├── munich/                  # processed Munich accident data (4 CSVs)
│   └── README.md                # sources, variables, licences, download steps
├── output/
│   ├── figures/                 # PNG, 200 dpi
│   └── tables/                  # did_estimates.csv, screening_scorecard.csv, key_numbers.json, …
└── docs/
    └── data_validation.md       # how the hand-collected data were checked
```

## Reproduce

```bash
# 1. R analysis (R ≥ 4.3)
Rscript -e 'install.packages(c("dplyr","tidyr","readr","fixest","sandwich","remotes"))'
Rscript -e 'remotes::install_github("synth-inference/synthdid")'
Rscript code/02_did_analysis.R

# 2. Figures (Python ≥ 3.10)
pip install -r requirements.txt
python code/03_figures.py
```

All scripts run from the repository root. They **fail loudly** if an input is missing. There is deliberately no simulated-data fallback, so made-up numbers can never be mistaken for results.

## Data

| Source | Content | Coverage |
|---|---|---|
| [ACEA](https://www.acea.auto) monthly press releases | New passenger car registrations: BEV, PHEV, total | 12 countries, Jan 2022 – Dec 2025 (576 rows) |
| [Unfallatlas](https://unfallatlas.statistikportal.de), Statistische Ämter des Bundes und der Länder | Every police-recorded accident with personal injury | City of Munich, 2016–2025 (49,252 accidents) |
| Bundesregierung, BAFA, EAFO, electrive, ÖAMTC | Grant amounts and policy dates | Germany, Austria and 10 candidate countries |

The German yearly sums in the ACEA panel match the KBA totals exactly: 524,219 BEVs in 2023, 380,609 in 2024 and 545,142 in 2025. See [`data/README.md`](data/README.md) and [`docs/data_validation.md`](docs/data_validation.md).

## Where this sits in the literature

- **Subsidies raise EV sales**, but many buyers would have bought anyway: Muehlegger & Rapson (2022); Haan, Santonja & Zaklan (2025); Fraunhofer ISI & Technopolis (2024).
- **Ending a subsidy is not the reverse of introducing one**, because of pull-forward buying: Mian & Sufi (2012); Lundberg et al. (2026) for Sweden.
- The closest study, **Creutzburg & Doerr (2026)**, uses a synthetic control and estimates a ~45% drop for Germany. However, ~70% of their synthetic Germany is the UK, which introduced a ZEV mandate in January 2024. This project complements it with a **transparent one-country comparison**, an EU country under the same CO₂ rules, and with the pull-forward months **explicitly removed**.

## Roadmap

- [x] Policy background, literature review, research design (Project Work 1)
- [x] Hand-collected 12-country registration panel and Munich accident panel
- [x] Country screening and choice of the comparison country
- [x] Preliminary DiD, synthetic DiD and placebo tests
- [ ] Final estimates and inference with the supervisor (Project Work 2)
- [ ] Munich DiD with the EV stock as a first stage (exploratory)
- [ ] Policy implications for the new German EV grant of 2026

## Skills demonstrated

**Causal inference:** difference-in-differences, synthetic control and synthetic DiD, placebo and permutation inference, HAC standard errors, few-treated-units problems.<br>
**Data work:** hand-built panel from 24 PDF releases, cross-checked against official totals; harmonising 10 yearly administrative files with changing schemas.<br>
**Visualisation:** one colour system, titles that state the finding, direct labels, uncertainty shown explicitly, a source line on every chart.<br>
**Reproducibility:** scripted pipeline from raw data to every number and figure.

---

<sub>Author: <b>Márton Csepregi</b> · ELTE Faculty of Economics, International Business Economics BSc · 2026.
Code: MIT licence. Data: see <a href="data/README.md">data/README.md</a> for source licences.
AI tools (Claude) helped with code and figure drafts. Their use is disclosed in the thesis according to ELTE rules.</sub>
