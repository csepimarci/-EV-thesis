# Data validation

The registration panel was typed in by hand from 24 ACEA PDF press releases, so it was checked in several independent ways.

## 1. Yearly totals vs official German figures

The German monthly BEV values in `data/acea_panel_monthly.csv` add up to the published yearly totals:

| Year | BEV registrations (sum of panel) | BEV share (panel) | Published |
|---|---:|---:|---|
| 2023 | 524,219 | 18.4% | 524,219 BEVs (KBA via electrive, Jan 2024) |
| 2024 | 380,609 | 13.5% | 380,609 BEVs, 13.5% share (KBA via EAFO, Jan 2025) |
| 2025 | 545,142 | 19.1% | 545,142 BEVs, record year (KBA via electrive, Jan 2026) |

## 2. Spot checks against the original PDFs

Individual cells were compared with the PDF tables. The reference value used while typing was Germany, July 2023: BEV = 48,682 and total = 243,277.

## 3. Structural checks (enforced in code)

`code/02_did_analysis.R` stops with an error if:

- the data file is missing (there is no simulated fallback);
- any share is missing;
- any country does not have exactly 48 months.

It also checks that the gap-based DiD estimate equals the two-way fixed-effects estimate from `fixest::feols`, to 1e-8.

## 4. Plausibility

Known market events are visible in the data where they should be:

- German pull-forward peaks in December 2022 (33.2%) and August 2023 (31.7%);
- the collapse in January 2024 (10.5%);
- the Italian subsidy round of June 2024 (3.6% → 8.3%);
- the Irish January and July number-plate bunching.

## Known open points

- Austria's own private bonus ended on 7 February 2025, which is why 2025 is reported only as an extension.
- The Munich car-hits-pedestrian count is **3,373** (sum of `munich_car_pedestrian_by_light.csv`). An earlier draft said 3,347, which should be corrected in the thesis text.
