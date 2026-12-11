# SADC Energy and Emissions Analysis

**How dependent is South Africa on coal, how does it compare with its SADC neighbours, and is its economy decoupling from emissions?**

This project builds a clean country-year panel for the 16 member states of the Southern African Development Community (SADC) from public Our World in Data (OWID) datasets, then analyses electricity generation, CO2 emissions and carbon intensity from 2000 to the latest available year.

**Tools:** Python (pandas, NumPy, Matplotlib) · reproducible script pipeline · open data

---

## Key findings

| Finding | Value |
|---|---|
| South Africa's coal share of electricity, 2000 → 2025 | **93.1% → 81.4%** |
| South Africa's wind + solar generation, 2014 → 2025 | **2.2 TWh → 30.8 TWh** (27% a year) |
| CO2 per person, South Africa vs average of the rest of SADC (2025) | **7.1 t vs 1.2 t** (about 6 times higher) |
| South Africa's real GDP vs CO2, 2000 → 2022 (index, 2000 = 100) | **GDP 203, CO2 112** |
| Carbon intensity of South Africa's GDP, 2000 → 2022 | **down 45%** |
| SADC countries generating more than 80% of power from coal | **South Africa, Botswana** |

1. **South Africa is still a coal economy, but the mix is shifting.** Coal fell from 93% to 81% of electricity since 2000. Most of the decline came after the first Renewable Energy Independent Power Producer Procurement Programme (REIPPPP) projects started generating in 2014 (coal was still 90% that year): wind and solar output grew roughly fourteenfold, to about 31 TWh.
2. **The region is split in two.** Most SADC countries run mainly on hydropower (DR Congo, Malawi, Mozambique, Zambia, Namibia, Eswatini). Only South Africa and Botswana depend on coal for more than 80% of their power, with Zimbabwe and Mauritius in between.
3. **South Africa is the region's emissions outlier.** At about 7.1 tonnes of CO2 per person it emits roughly six times the average of the other 15 members.
4. **Relative decoupling, not absolute.** Real GDP roughly doubled between 2000 and 2022 while CO2 rose only about 12%, so the carbon intensity of the economy fell by 45%. Emissions have not yet fallen in absolute terms for a sustained period, and the carbon intensity of the South African economy remains about four times that of the rest of SADC.

## Charts

![South Africa electricity mix](outputs/figures/01_sa_electricity_mix.png)
![Coal vs renewables in SADC](outputs/figures/02_sadc_coal_vs_renewables.png)
![CO2 per capita in SADC](outputs/figures/03_sadc_co2_per_capita.png)
![South Africa decoupling index](outputs/figures/04_sa_decoupling_index.png)
![Carbon intensity](outputs/figures/05_carbon_intensity_sa_vs_sadc.png)

## Data

| Dataset | Source | Licence |
|---|---|---|
| Energy (electricity generation by source, shares) | [owid/energy-data](https://github.com/owid/energy-data) (Ember, Energy Institute) | CC BY 4.0 |
| CO2 and GHG emissions, population, GDP | [owid/co2-data](https://github.com/owid/co2-data) (Global Carbon Project, Maddison Project) | CC BY 4.0 |

The processed panel (`data/processed/sadc_energy_emissions_panel.csv`) has 416 country-year rows and 23 variables. Raw files are not stored in the repository; the download script fetches the latest versions.

## Method

1. **Download** (`src/01_download_data.py`): fetches the two OWID CSV files.
2. **Clean** (`src/02_clean_data.py`): merges energy and emissions data on country and year, keeps the 16 SADC members from 2000 onwards, checks that every country is present and that there are no duplicate country-years, adds GDP per capita, and reports missing values.
3. **Analyse** (`src/03_analyse.py`): produces the five charts, the summary tables in `outputs/tables/` and the headline findings. The rest-of-SADC carbon intensity is GDP-weighted (total CO2 divided by total GDP), so large economies count for more than small ones.

## How to run

```bash
git clone https://github.com/DIGeagh/sadc-energy-emissions-analysis.git
cd sadc-energy-emissions-analysis
pip install -r requirements.txt
python src/01_download_data.py
python src/02_clean_data.py
python src/03_analyse.py
```

## Limitations

- GDP in the OWID data currently ends in 2022, so the decoupling and carbon-intensity analysis stops there.
- The most recent year of electricity data (2025 for South Africa) may be revised as final statistics are published, and small countries' latest data is 2022–2024.
- Electricity data for small island states (Comoros, Seychelles) is sparse and mostly oil-based.
- CO2 figures cover fossil fuels and industry only, excluding land-use change.

## Author

**Darlington Itai Gavi**, data analyst and economist ([LinkedIn](https://www.linkedin.com/in/darlington-gavi-30a515167))
