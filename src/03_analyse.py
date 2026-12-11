"""Analyse the SADC panel and produce the figures and tables used in the README."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "data" / "processed" / "sadc_energy_emissions_panel.csv"
FIG, TAB = ROOT / "outputs" / "figures", ROOT / "outputs" / "tables"

SA = "South Africa"
HIGHLIGHT, MUTED, GRID = "#C0392B", "#7F8C8D", "#E5E5E5"
plt.rcParams.update({
    "figure.dpi": 150, "font.size": 10, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
})


def save(fig, name):
    fig.tight_layout()
    fig.savefig(FIG / name, bbox_inches="tight")
    plt.close(fig)
    print(f"  figure: outputs/figures/{name}")


def latest(df, col):
    """Most recent non-missing value of `col` for each country."""
    d = df.dropna(subset=[col]).sort_values("year").groupby("country").tail(1)
    return d[["country", "year", col]].set_index("country")


def fig_sa_mix(p):
    sa = p[p.country == SA].set_index("year")
    sources = {
        "Coal": "coal_electricity", "Gas & oil": ["gas_electricity", "oil_electricity"],
        "Nuclear": "nuclear_electricity", "Hydro": "hydro_electricity",
        "Wind": "wind_electricity", "Solar": "solar_electricity",
        "Other renewables": "other_renewable_electricity",
    }
    mix = pd.DataFrame({k: sa[v].sum(axis=1) if isinstance(v, list) else sa[v] for k, v in sources.items()}).dropna(how="all").fillna(0)
    colours = ["#4D4D4D", "#A6761D", "#7570B3", "#1F78B4", "#33A02C", "#F1C232", "#B2DF8A"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.stackplot(mix.index, mix.T.values, labels=mix.columns, colors=colours, alpha=0.9)
    ax.set_title("South Africa's electricity generation by source (TWh)", loc="left", fontweight="bold")
    ax.set_ylabel("TWh")
    ax.legend(ncol=4, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.12), frameon=False)
    ax.set_xlim(mix.index.min(), mix.index.max())
    save(fig, "01_sa_electricity_mix.png")
    shares = (mix.div(mix.sum(axis=1), axis=0) * 100).round(1)
    shares.to_csv(TAB / "sa_electricity_mix_share_pct.csv")
    return mix


def fig_coal_vs_renewables(p):
    d = latest(p, "coal_share_elec").join(latest(p, "renewables_share_elec")[["renewables_share_elec"]]).dropna()
    d = d.sort_values("coal_share_elec")
    fig, ax = plt.subplots(figsize=(8, 5))
    y = np.arange(len(d))
    ax.barh(y - 0.2, d["coal_share_elec"], height=0.4, color=["#4D4D4D" if c != SA else HIGHLIGHT for c in d.index], label="Coal")
    ax.barh(y + 0.2, d["renewables_share_elec"], height=0.4, color="#33A02C", label="Renewables (incl. hydro)")
    ax.set_yticks(y, d.index)
    ax.set_xlabel("Share of electricity generation (%)")
    ax.set_title(f"Coal vs renewables in electricity, SADC (latest year, {int(d['year'].min())}-{int(d['year'].max())})", loc="left", fontweight="bold")
    ax.legend(frameon=False, loc="lower right")
    save(fig, "02_sadc_coal_vs_renewables.png")
    d.round(1).to_csv(TAB / "sadc_coal_renewables_share_latest.csv")
    return d


def fig_co2_per_capita(p):
    d = latest(p, "co2_per_capita").sort_values("co2_per_capita")
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(d.index, d["co2_per_capita"], color=[HIGHLIGHT if c == SA else MUTED for c in d.index])
    for i, v in enumerate(d["co2_per_capita"]):
        ax.text(v + 0.1, i, f"{v:.2f}", va="center", fontsize=8)
    yr = int(d["year"].max())
    ax.set_xlabel("Tonnes of CO2 per person (fossil fuels and industry)")
    ax.set_title(f"CO2 emissions per person, SADC ({yr})", loc="left", fontweight="bold")
    save(fig, "03_sadc_co2_per_capita.png")
    d.round(3).to_csv(TAB / "sadc_co2_per_capita_latest.csv")
    return d


def fig_decoupling(p):
    sa = p[p.country == SA].set_index("year")[["gdp", "co2", "electricity_generation"]].dropna()
    base = sa.index.min()
    idx = sa / sa.loc[base] * 100
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(idx.index, idx["gdp"], color="#1F78B4", lw=2, label="Real GDP")
    ax.plot(idx.index, idx["co2"], color=HIGHLIGHT, lw=2, label="CO2 emissions")
    ax.plot(idx.index, idx["electricity_generation"], color=MUTED, lw=1.5, ls="--", label="Electricity generation")
    ax.axhline(100, color="black", lw=0.6)
    ax.set_title(f"South Africa: growth, emissions and power ({base} = 100)", loc="left", fontweight="bold")
    ax.set_ylabel(f"Index, {base} = 100")
    ax.legend(frameon=False)
    save(fig, "04_sa_decoupling_index.png")
    idx.round(1).to_csv(TAB / "sa_decoupling_index.csv")
    return idx


def fig_carbon_intensity(p):
    d = p.dropna(subset=["co2_per_gdp"])
    sa = d[d.country == SA].set_index("year")["co2_per_gdp"]
    rest = d[d.country != SA].groupby("year").apply(lambda g: g["co2"].sum() / g["gdp"].sum() * 1e9, include_groups=False)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(sa.index, sa.values, color=HIGHLIGHT, lw=2, label="South Africa")
    ax.plot(rest.index, rest.values, color=MUTED, lw=2, label="Rest of SADC (GDP-weighted)")
    ax.set_ylabel("kg CO2 per international $ of GDP")
    ax.set_title("Carbon intensity of the economy", loc="left", fontweight="bold")
    ax.legend(frameon=False)
    save(fig, "05_carbon_intensity_sa_vs_sadc.png")
    out = pd.DataFrame({"south_africa": sa, "rest_of_sadc": rest}).round(3)
    out.to_csv(TAB / "carbon_intensity.csv")
    return out


def cagr(first, last, years):
    return (last / first) ** (1 / years) - 1


def main() -> None:
    FIG.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    p = pd.read_csv(PANEL)
    print("Building figures and tables ...")
    mix = fig_sa_mix(p)
    shares = fig_coal_vs_renewables(p)
    pc = fig_co2_per_capita(p)
    idx = fig_decoupling(p)
    ci = fig_carbon_intensity(p)

    # Headline numbers for the README
    y0, y1 = mix.index.min(), mix.index.max()
    sa_share = mix.div(mix.sum(axis=1), axis=0) * 100
    ws = mix["Wind"] + mix["Solar"]
    ws_2014, ws_last = ws.loc[2014], ws.loc[y1]
    sadc_pc_mean = pc.drop(SA)["co2_per_capita"].mean()
    ci_change = (ci["south_africa"].iloc[-1] / ci["south_africa"].iloc[0] - 1) * 100
    facts = {
        f"SA coal share of electricity {y0}": round(sa_share.loc[y0, "Coal"], 1),
        f"SA coal share of electricity {y1}": round(sa_share.loc[y1, "Coal"], 1),
        f"SA wind + solar generation 2014 (TWh)": round(ws_2014, 2),
        f"SA wind + solar generation {y1} (TWh)": round(ws_last, 2),
        f"SA wind + solar CAGR 2014-{y1} (%)": round(cagr(ws_2014, ws_last, y1 - 2014) * 100, 1),
        f"SA CO2 per person {int(pc.loc[SA, 'year'])} (t)": round(pc.loc[SA, "co2_per_capita"], 2),
        "Mean CO2 per person, rest of SADC (t)": round(sadc_pc_mean, 2),
        "SA multiple of rest-of-SADC mean": round(pc.loc[SA, "co2_per_capita"] / sadc_pc_mean, 1),
        f"SA real GDP index {int(idx.index.max())} ({int(idx.index.min())}=100)": round(idx["gdp"].iloc[-1], 1),
        f"SA CO2 index {int(idx.index.max())} ({int(idx.index.min())}=100)": round(idx["co2"].iloc[-1], 1),
        f"SA carbon intensity change {int(ci.index.min())}-{int(ci.index.max())} (%)": round(ci_change, 1),
        "SADC countries generating >80% of power from coal": ", ".join(shares[shares.coal_share_elec > 80].index),
    }
    pd.Series(facts, name="value").to_csv(TAB / "headline_findings.csv")
    print("\nHeadline findings:")
    for k, v in facts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
