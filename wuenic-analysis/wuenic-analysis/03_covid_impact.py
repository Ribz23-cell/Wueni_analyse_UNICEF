"""
03_covid_impact.py
------------------
Mesure de l'impact de la COVID-19 sur la couverture vaccinale.
- Variation 2019 → 2021 (chute pendant la pandémie)
- Récupération 2021 → 2024
- Comparaison par région UNICEF
- Pays avec la plus forte chute
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

WUENIC_FILE = "data/wuenic2024rev_web-update.xlsx"
os.makedirs("outputs", exist_ok=True)

REGION_LABELS = {
    "WCAR": "Afrique Ouest/Centre",
    "ESAR": "Afrique Est/Australe",
    "MENA": "Moyen-Orient/Afrique Nord",
    "LACR": "Amérique Latine/Caraïbes",
    "EAPR": "Asie Est/Pacifique",
    "ECAR": "Europe/Asie Centrale",
    "ROSA": "Asie du Sud",
    "Non-programme": "Hors programme",
}


def load_data(filepath):
    xl = pd.ExcelFile(filepath)
    sheets = [s for s in xl.sheet_names if s != "regional_global"]
    frames = [pd.read_excel(filepath, sheet_name=s) for s in sheets]
    return pd.concat(frames, ignore_index=True)


# ── 1. Impact COVID par région (DTP3) ────────────────────────────────────────
def analyze_covid_impact(df):
    df_dtp3 = df[df["vaccine"] == "DTP3"].copy()
    cols = ["2019", "2020", "2021", "2022", "2023", "2024"]
    region_avg = df_dtp3.groupby("unicef_region")[cols].mean().round(1)
    region_avg["chute_covid"] = (region_avg["2021"] - region_avg["2019"]).round(1)
    region_avg["recuperation"] = (region_avg["2024"] - region_avg["2021"]).round(1)
    region_avg["recupere_2024"] = region_avg["2024"] >= region_avg["2019"]
    region_avg.index = [REGION_LABELS.get(r, r) for r in region_avg.index]
    return region_avg.sort_values("chute_covid")


def plot_covid_impact(region_avg):
    fig, axes = plt.subplots(1, 2, figsize=(14, 6))

    # Chute 2019→2021
    ax1 = axes[0]
    colors_drop = ["#D85A30" if v < 0 else "#1D9E75" for v in region_avg["chute_covid"]]
    bars = ax1.barh(region_avg.index, region_avg["chute_covid"], color=colors_drop, height=0.6)
    for bar, val in zip(bars, region_avg["chute_covid"]):
        xpos = bar.get_width() - 0.2 if val < 0 else bar.get_width() + 0.1
        ax1.text(xpos, bar.get_y() + bar.get_height() / 2,
                 f"{val:+.1f}pts", va="center", fontsize=9)
    ax1.axvline(0, color="black", linewidth=0.8)
    ax1.set_title("Chute de couverture DTP3\n2019 → 2021 (COVID)", fontsize=11, fontweight="bold")
    ax1.set_xlabel("Variation en points de %")
    ax1.tick_params(axis="y", labelsize=9)

    # Récupération 2021→2024
    ax2 = axes[1]
    colors_rec = ["#D85A30" if v < 0 else "#378ADD" for v in region_avg["recuperation"]]
    bars2 = ax2.barh(region_avg.index, region_avg["recuperation"], color=colors_rec, height=0.6)
    for bar, val in zip(bars2, region_avg["recuperation"]):
        xpos = bar.get_width() - 0.2 if val < 0 else bar.get_width() + 0.1
        ax2.text(xpos, bar.get_y() + bar.get_height() / 2,
                 f"{val:+.1f}pts", va="center", fontsize=9)
    ax2.axvline(0, color="black", linewidth=0.8)
    ax2.set_title("Récupération DTP3\n2021 → 2024", fontsize=11, fontweight="bold")
    ax2.set_xlabel("Variation en points de %")
    ax2.tick_params(axis="y", labelsize=9)
    ax2.set_yticklabels([])

    plt.suptitle("Impact de la COVID-19 sur la vaccination — DTP3 par région UNICEF",
                 fontsize=13, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig("outputs/05_covid_impact_regions.png", dpi=150, bbox_inches="tight")
    plt.close()
    print("Graphique sauvegardé : outputs/05_covid_impact_regions.png")


# ── 2. Trajectoire 2015–2024 par région ──────────────────────────────────────
def plot_regional_trajectories(df):
    df_dtp3 = df[df["vaccine"] == "DTP3"].copy()
    years = [str(y) for y in range(2015, 2025)]
    df_long = df_dtp3.melt(
        id_vars=["unicef_region", "country", "iso3"],
        value_vars=years,
        var_name="year",
        value_name="coverage"
    )
    df_long["year"] = df_long["year"].astype(int)
    df_long = df_long.dropna(subset=["coverage"])
    region_trend = df_long.groupby(["unicef_region", "year"])["coverage"].mean().reset_index()

    fig, ax = plt.subplots(figsize=(13, 6))
    palette = ["#378ADD", "#1D9E75", "#D85A30", "#534AB7", "#BA7517", "#0F6E56", "#993C1D", "#888780"]

    for i, (region, grp) in enumerate(region_trend.groupby("unicef_region")):
        label = REGION_LABELS.get(region, region)
        ax.plot(grp["year"], grp["coverage"], marker="o", markersize=4,
                linewidth=2, label=label, color=palette[i % len(palette)])

    ax.axvspan(2020, 2021, alpha=0.1, color="#D85A30")
    ax.text(2020.5, 62, "COVID", ha="center", fontsize=9, color="#D85A30")
    ax.axhline(90, color="gray", linestyle="--", linewidth=1, alpha=0.5, label="Cible OMS 90%")
    ax.set_xlabel("Année", fontsize=11)
    ax.set_ylabel("Couverture DTP3 moyenne (%)", fontsize=11)
    ax.set_title("Trajectoires DTP3 par région UNICEF — 2015 à 2024", fontsize=13, fontweight="bold")
    ax.set_ylim(60, 100)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=8, loc="lower right")
    plt.tight_layout()
    plt.savefig("outputs/06_regional_trajectories.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/06_regional_trajectories.png")


# ── 3. Top 20 pays avec plus forte chute COVID ───────────────────────────────
def plot_top_covid_drops(df):
    df_dtp3 = df[df["vaccine"] == "DTP3"].copy()
    df_dtp3["chute"] = df_dtp3["2021"].astype(float) - df_dtp3["2019"].astype(float)
    worst = df_dtp3.dropna(subset=["chute"]).nsmallest(20, "chute")[
        ["country", "unicef_region", "2019", "2021", "2024", "chute"]
    ]

    fig, ax = plt.subplots(figsize=(10, 8))
    ax.barh(worst["country"], worst["chute"], color="#D85A30", height=0.6)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.set_xlabel("Variation couverture DTP3 en points (%)", fontsize=11)
    ax.set_title("20 pays avec la plus forte chute DTP3\npendant la COVID (2019→2021)",
                 fontsize=12, fontweight="bold")
    ax.tick_params(axis="y", labelsize=9)
    plt.tight_layout()
    plt.savefig("outputs/07_top_covid_drops.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/07_top_covid_drops.png")

    print("\nTop 20 chutes COVID (DTP3) :")
    print(worst.to_string(index=False))
    return worst


# ── 4. Export ─────────────────────────────────────────────────────────────────
def export_covid_csv(region_avg, worst):
    region_avg.to_csv("outputs/covid_impact_by_region.csv")
    worst.to_csv("outputs/covid_top_drops.csv", index=False)
    print("CSV exportés dans outputs/")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Chargement des données...")
    df = load_data(WUENIC_FILE)

    print("Analyse de l'impact COVID...")
    region_avg = analyze_covid_impact(df)
    print("\nImpact COVID par région :")
    print(region_avg[["2019", "2021", "2024", "chute_covid", "recuperation"]].to_string())

    plot_covid_impact(region_avg)
    plot_regional_trajectories(df)
    worst = plot_top_covid_drops(df)
    export_covid_csv(region_avg, worst)

    print("\nAnalyse COVID terminée.")
