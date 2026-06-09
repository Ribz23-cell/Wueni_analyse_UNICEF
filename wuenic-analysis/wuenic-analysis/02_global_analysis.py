"""
02_global_analysis.py
---------------------
Analyse globale de la couverture vaccinale mondiale.
- Couverture 2024 par vaccin et par région
- Évolution historique DTP3 (traceur principal)
- Enfants non-vaccinés en 2024
- Pays en situation critique (<50%)
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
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
    df_countries = pd.concat(frames, ignore_index=True)
    df_rg = pd.read_excel(filepath, sheet_name="regional_global")
    return df_countries, df_rg


# ── 1. Couverture mondiale 2024 par vaccin ───────────────────────────────────
def plot_global_coverage_2024(df_rg):
    global_2024 = (
        df_rg[(df_rg["region"] == "Global") & (df_rg["year"] == 2024)]
        .sort_values("coverage", ascending=True)
    )

    fig, ax = plt.subplots(figsize=(10, 7))
    colors = ["#D85A30" if v < 70 else "#378ADD" for v in global_2024["coverage"]]
    bars = ax.barh(global_2024["vaccine"], global_2024["coverage"], color=colors, height=0.6)

    for bar, val in zip(bars, global_2024["coverage"]):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val}%", va="center", fontsize=10)

    ax.axvline(90, color="gray", linestyle="--", linewidth=1, alpha=0.6, label="Cible OMS 90%")
    ax.set_xlabel("Couverture (%)", fontsize=11)
    ax.set_title("Couverture vaccinale mondiale par vaccin — 2024", fontsize=13, fontweight="bold")
    ax.set_xlim(0, 105)
    ax.legend(fontsize=9)
    ax.tick_params(axis="y", labelsize=10)
    ax.tick_params(axis="x", labelsize=10)
    plt.tight_layout()
    plt.savefig("outputs/01_global_coverage_2024.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/01_global_coverage_2024.png")


# ── 2. Évolution DTP3 mondial 1990–2024 ─────────────────────────────────────
def plot_dtp3_trend(df_rg):
    dtp3_global = df_rg[
        (df_rg["region"] == "Global") & (df_rg["vaccine"] == "DTP3") & (df_rg["year"] >= 1990)
    ].sort_values("year")

    fig, ax = plt.subplots(figsize=(12, 5))
    ax.plot(dtp3_global["year"], dtp3_global["coverage"],
            color="#378ADD", linewidth=2.5, marker="o", markersize=4)
    ax.fill_between(dtp3_global["year"], dtp3_global["coverage"], alpha=0.1, color="#378ADD")

    # Zone COVID
    ax.axvspan(2020, 2021, alpha=0.12, color="#D85A30", label="Période COVID-19")
    ax.axhline(90, color="gray", linestyle="--", linewidth=1, alpha=0.6, label="Cible OMS 90%")

    ax.set_xlabel("Année", fontsize=11)
    ax.set_ylabel("Couverture DTP3 (%)", fontsize=11)
    ax.set_title("Évolution de la couverture DTP3 mondiale — 1990 à 2024", fontsize=13, fontweight="bold")
    ax.set_ylim(60, 100)
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%d%%"))
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("outputs/02_dtp3_trend_global.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/02_dtp3_trend_global.png")


# ── 3. Couverture DTP3 par région en 2024 ───────────────────────────────────
def plot_regional_dtp3(df_countries):
    df_dtp3 = df_countries[df_countries["vaccine"] == "DTP3"]
    region_avg = df_dtp3.groupby("unicef_region")["2024"].mean().round(1).sort_values()
    region_avg.index = [REGION_LABELS.get(r, r) for r in region_avg.index]

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#D85A30" if v < 85 else "#1D9E75" for v in region_avg.values]
    bars = ax.barh(region_avg.index, region_avg.values, color=colors, height=0.6)

    for bar, val in zip(bars, region_avg.values):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{val}%", va="center", fontsize=10)

    ax.axvline(85, color="gray", linestyle="--", linewidth=1, alpha=0.6, label="Moyenne mondiale 85%")
    ax.set_xlabel("Couverture DTP3 moyenne (%)", fontsize=11)
    ax.set_title("Couverture DTP3 par région UNICEF — 2024", fontsize=13, fontweight="bold")
    ax.set_xlim(0, 105)
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig("outputs/03_regional_dtp3_2024.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/03_regional_dtp3_2024.png")


# ── 4. Enfants non-vaccinés en 2024 (millions) ──────────────────────────────
def plot_unvaccinated_2024(df_rg):
    g2024 = df_rg[(df_rg["region"] == "Global") & (df_rg["year"] == 2024)].copy()
    g2024["unvaccinated_M"] = (
        g2024["unvaccinated"]
        .str.replace(",", "", regex=False)
        .astype(float) / 1_000_000
    ).round(1)
    g2024 = g2024.sort_values("unvaccinated_M", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 7))
    bars = ax.barh(g2024["vaccine"], g2024["unvaccinated_M"],
                   color="#534AB7", height=0.6)
    for bar, val in zip(bars, g2024["unvaccinated_M"]):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
                f"{val}M", va="center", fontsize=9)

    ax.set_xlabel("Enfants non-vaccinés (millions)", fontsize=11)
    ax.set_title("Enfants non-vaccinés dans le monde par vaccin — 2024", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig("outputs/04_unvaccinated_global_2024.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/04_unvaccinated_global_2024.png")


# ── 5. Export CSV ─────────────────────────────────────────────────────────────
def export_csv(df_countries, df_rg):
    df_rg[df_rg["year"] == 2024].to_csv("outputs/global_coverage_2024.csv", index=False)
    df_dtp3 = df_countries[df_countries["vaccine"] == "DTP3"][
        ["unicef_region", "iso3", "country", "vaccine", "2024", "2023", "2022", "2019", "2015", "2000"]
    ]
    df_dtp3.to_csv("outputs/dtp3_by_country.csv", index=False)
    print("CSV exportés dans outputs/")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Chargement des données...")
    df_countries, df_rg = load_data(WUENIC_FILE)

    print("Génération des graphiques...")
    plot_global_coverage_2024(df_rg)
    plot_dtp3_trend(df_rg)
    plot_regional_dtp3(df_countries)
    plot_unvaccinated_2024(df_rg)
    export_csv(df_countries, df_rg)

    # Affichage console : pays critiques
    df_dtp3 = df_countries[df_countries["vaccine"] == "DTP3"]
    critical = df_dtp3[df_dtp3["2024"] < 50][["country", "unicef_region", "2024"]].sort_values("2024")
    print(f"\nPays DTP3 < 50% en 2024 ({len(critical)}) :")
    print(critical.to_string(index=False))

    print("\nAnalyse globale terminée.")
