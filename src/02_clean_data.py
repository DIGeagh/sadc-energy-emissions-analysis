"""Build a tidy SADC country-year panel from the raw OWID files.

Output: data/processed/sadc_energy_emissions_panel.csv
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"

# The 16 member states of the Southern African Development Community (SADC)
SADC = [
    "Angola", "Botswana", "Comoros", "Democratic Republic of Congo", "Eswatini",
    "Lesotho", "Madagascar", "Malawi", "Mauritius", "Mozambique", "Namibia",
    "Seychelles", "South Africa", "Tanzania", "Zambia", "Zimbabwe",
]
START_YEAR = 2000

ENERGY_COLS = [
    "electricity_generation", "coal_electricity", "gas_electricity", "oil_electricity",
    "nuclear_electricity", "hydro_electricity", "solar_electricity", "wind_electricity",
    "other_renewable_electricity", "coal_share_elec", "renewables_share_elec",
    "low_carbon_share_elec", "per_capita_electricity",
]
CO2_COLS = ["population", "gdp", "co2", "co2_per_capita", "co2_per_gdp", "coal_co2"]


def main() -> None:
    energy = pd.read_csv(RAW / "owid-energy-data.csv", usecols=["country", "year", "iso_code", *ENERGY_COLS])
    co2 = pd.read_csv(RAW / "owid-co2-data.csv", usecols=["country", "year", *CO2_COLS])

    panel = (
        energy.merge(co2, on=["country", "year"], how="outer")
        .query("country in @SADC and year >= @START_YEAR")
        .sort_values(["country", "year"])
        .reset_index(drop=True)
    )

    # Checks: every SADC country present, no duplicate country-years
    missing = set(SADC) - set(panel["country"])
    assert not missing, f"Countries missing from source data: {missing}"
    assert not panel.duplicated(["country", "year"]).any(), "Duplicate country-year rows"

    # Derived variable: GDP per capita (OWID GDP is in constant international dollars)
    panel["gdp_per_capita"] = panel["gdp"] / panel["population"]

    PROCESSED.mkdir(parents=True, exist_ok=True)
    out = PROCESSED / "sadc_energy_emissions_panel.csv"
    panel.to_csv(out, index=False)

    print(f"Saved {len(panel):,} rows x {panel.shape[1]} columns to {out}")
    print("Latest year with data, by variable:")
    for col in ["electricity_generation", "co2", "gdp"]:
        print(f"  {col:<24} {int(panel.dropna(subset=[col])['year'].max())}")
    print("Missing values (share of rows):")
    print(panel[ENERGY_COLS + CO2_COLS].isna().mean().round(2).sort_values(ascending=False).head(8).to_string())


if __name__ == "__main__":
    main()
