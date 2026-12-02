# Data

## `acea_panel_monthly.csv` — new car registrations

| Column | Meaning |
|---|---|
| `country` | English country name (Germany = treated) |
| `month` | `YYYY-MM` |
| `bev` | New battery-electric passenger cars (M1) |
| `phev` | New plug-in hybrid passenger cars |
| `total` | All new passenger cars |
| `acea_release` | The ACEA monthly press release the row was typed from |
| `release_column` | Whether the value is the release's current-year or previous-year column |

- **Coverage:** 12 countries (Austria, Belgium, Czechia, Denmark, Finland, France, Germany, Ireland, Italy, Netherlands, Portugal, Spain) × 48 months (Jan 2022 – Dec 2025) = 576 rows. The panel is balanced and has no missing values.
- **Source:** ACEA, *New car registrations by market and power source*, monthly press releases from 2023 and 2025. Each release also reports the same month of the previous year, so 24 releases cover four years. ACEA takes the German figures from the Kraftfahrt-Bundesamt (KBA).
- **Collection:** typed by hand from the PDF tables and then validated (see [`../docs/data_validation.md`](../docs/data_validation.md)).
- **Outcome used in the analysis:** `share = 100 * bev / total`.

## `munich/` — road accidents in Munich (side analysis)

Produced by `code/01_munich_accidents.R` from the Unfallatlas.

| File | Content |
|---|---|
| `munich_accidents.csv` | One row per accident (49,252 rows), 2016–2025 |
| `munich_monthly_by_group.csv` | Monthly counts by accident group and severity |
| `munich_yearly_by_group.csv` | Yearly counts and the share killed or seriously injured (KSI) |
| `munich_car_pedestrian_by_light.csv` | Car-hits-pedestrian accidents by year and light conditions |

**Variables in `munich_accidents.csv`:** `severity` (1 fatal, 2 serious, 3 slight); `kind` (UART, 6 = vehicle–pedestrian); `car`, `ped`, `bike`, `moto`, `goods`, `other` (1 = that road-user type was involved); `light` (0 daylight, 1 twilight, 2 darkness); `group` (mutually exclusive: Car–pedestrian, Car–bicycle, Car–motorcycle, Car–car, Car–truck/bus/tram, No car).

**Selection:** Munich (kreisfreie Stadt) = `ULAND 09`, `UREGBEZ 1`, `UKREIS 62`.

**Schema changes handled in the script:** `IstSonstig` → `IstSonstige`; in 2017 light conditions are named `LICHT`; `IstGkfz` (goods vehicles) is missing in 2017 and is set to 0, because those vehicles are counted under "other" that year.

### Getting the raw files (not in the repository, ~380 MB)

1. Open the Unfallatlas download page: <https://unfallatlas.statistikportal.de> → *Download* (or the OpenGeodata NRW mirror).
2. Download `Unfallorte20XX_EPSG25832_CSV.zip` for each year from 2016 to 2025.
3. Unzip each file into `data/raw/unfallatlas/Unfallorte20XX_CSV/`.
4. Run `Rscript code/01_munich_accidents.R` from the repository root.

`data/raw/` is listed in `.gitignore`.

## Licences and citation

- **Unfallatlas:** © Statistische Ämter des Bundes und der Länder. Published as open data under the *Datenlizenz Deutschland – Namensnennung – Version 2.0* (dl-de/by-2-0). Cite as: Statistische Ämter des Bundes und der Länder (2026), *Unfallatlas*, data for 2016–2025.
- **ACEA:** registration figures are reproduced from ACEA's public press releases for research purposes, with attribution. Cite as: ACEA (2026), *New car registrations*, monthly press releases, European Automobile Manufacturers' Association.
- **Policy information** (grant amounts, dates): Bundesregierung, BAFA, European Alternative Fuels Observatory, electrive, ÖAMTC and national government sources, as cited in the thesis.
