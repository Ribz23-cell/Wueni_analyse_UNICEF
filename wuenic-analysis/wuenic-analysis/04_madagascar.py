"""
04_madagascar.py
----------------
Analyse détaillée de la couverture vaccinale à Madagascar.
- Profil multi-vaccins 2024 vs 2019
- Tendance historique DTP3 (1988–2024)
- Classement dans la région ESAR
- Données des enquêtes ménages (survey)
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os

WUENIC_FILE = "data/wuenic2024rev_web-update.xlsx"
SURVEY_FILE = "data/survey-data_wuenic2024rev.xlsx"
os.makedirs("outputs", exist_ok=True)

VACCINES_MAIN = ["BCG", "DTP1", "DTP3", "MCV1", "MCV2", "POL3", "HEPB3", "HIB3", "PCV3"]


def load_wuenic(filepath):
    xl = pd.ExcelFile(filepath)
    sheets = [s for s in xl.sheet_names if s != "regional_global"]
    frames = [pd.read_excel(filepath, sheet_name=s) for s in sheets]
    return pd.concat(frames, ignore_index=True)


def load_survey(filepath):
    return pd.read_excel(filepath, sheet_name="Data", header=1)


# ── 1. Profil vaccinal Madagascar 2024 vs 2019 ───────────────────────────────
def plot_mdg_profile(df):
    mdg = df[df["iso3"] == "MDG"].copy()
    data = []
    for v in VACCINES_MAIN:
        row = mdg[mdg["vaccine"] == v]
        if not row.empty:
            data.append({
                "vaccine": v,
                "2024": row["2024"].values[0],
                "2019": row["2019"].values[0] if pd.notna(row["2019"].values[0]) else None,
            })
    df_mdg = pd.DataFrame(data)

    x = range(len(df_mdg))
    width = 0.35
    fig, ax = plt.subplots(figsize=(12, 6))
    bars1 = ax.bar([i - width / 2 for i in x], df_mdg["2024"], width,
                   label="2024", color="#3C3489")
    bars2 = ax.bar([i + width / 2 for i in x], df_mdg["2019"], width,
                   label="2019", color="#AFA9EC")

    for bar in bars1:
        h = bar.get_height()
        if pd.notna(h):
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1, f"{int(h)}%",
                    ha="center", va="bottom", fontsize=8, color="#3C3489")
    for bar in bars2:
        h = bar.get_height()
        if pd.notna(h):
            ax.text(bar.get_x() + bar.get_width() / 2, h + 1, f"{int(h)}%",
                    ha="center", va="bottom", fontsize=8, color="#534AB7")

    ax.axhline(90, color="gray", linestyle="--", linewidth=1, alpha=0.5, label="Cible OMS 90%")
    ax.set_xticks(list(x))
    ax.set_xticklabels(df_mdg["vaccine"], fontsize=11)
    ax.set_ylabel("Couverture (%)", fontsize=11)
    ax.set_ylim(0, 110)
    ax.set_title("Madagascar — Profil vaccinal 2024 vs 2019", fontsize=13, fontweight="bold")
    ax.legend(fontsize=10)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("outputs/08_madagascar_profile.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/08_madagascar_profile.png")


# ── 2. Tendance historique DTP3 Madagascar ───────────────────────────────────
def plot_mdg_dtp3_trend(df):
    mdg_dtp3 = df[(df["iso3"] == "MDG") & (df["vaccine"] == "DTP3")].copy()
    years = [str(y) for y in range(1988, 2025)]
    trend = mdg_dtp3[years].T.squeeze()
    trend.index = trend.index.astype(int)
    trend = trend.dropna()

    fig, ax = plt.subplots(figsize=(13, 5))
    ax.plot(trend.index, trend.values, color="#D85A30", linewidth=2.5,
            marker="o", markersize=5, label="Madagascar DTP3")
    ax.fill_between(trend.index, trend.values, alpha=0.1, color="#D85A30")

    # Ligne médiane mondiale 2024
    ax.axhline(85, color="#378ADD", linestyle="--", linewidth=1.2,
               alpha=0.7, label="Médiane mondiale 2024 (85%)")
    ax.axhline(90, color="gray", linestyle=":", linewidth=1, alpha=0.5, label="Cible OMS (90%)")
    ax.axvspan(2020, 2021, alpha=0.1, color="orange", label="COVID-19")

    ax.set_xlabel("Année (cohorte)", fontsize=11)
    ax.set_ylabel("Couverture DTP3 (%)", fontsize=11)
    ax.set_title("Madagascar — Évolution de la couverture DTP3 (1988–2024)", fontsize=13, fontweight="bold")
    ax.set_ylim(20, 100)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig("outputs/09_madagascar_dtp3_trend.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/09_madagascar_dtp3_trend.png")


# ── 3. Classement Madagascar dans la région ESAR ────────────────────────────
def plot_esar_ranking(df):
    df_dtp3 = df[df["vaccine"] == "DTP3"].copy()
    esar = df_dtp3[df_dtp3["unicef_region"] == "ESAR"][["country", "iso3", "2024"]].dropna()
    esar = esar.sort_values("2024", ascending=True)
    mdg_rank = esar["iso3"].tolist().index("MDG") + 1
    n_total = len(esar)

    fig, ax = plt.subplots(figsize=(10, 9))
    colors = ["#D85A30" if iso == "MDG" else "#378ADD" for iso in esar["iso3"]]
    ax.barh(esar["country"], esar["2024"], color=colors, height=0.65)

    for _, row in esar.iterrows():
        ax.text(row["2024"] + 0.5, esar[esar["country"] == row["country"]].index[0],
                f"{int(row['2024'])}%", va="center", fontsize=8)

    ax.axvline(85, color="gray", linestyle="--", linewidth=1, alpha=0.6, label="Mondiale 85%")
    ax.set_xlabel("Couverture DTP3 2024 (%)", fontsize=11)
    ax.set_title(f"Classement DTP3 en région ESAR — 2024\nMadagascar : {mdg_rank}e sur {n_total}",
                 fontsize=12, fontweight="bold")
    ax.set_xlim(0, 110)
    ax.legend(fontsize=9)
    ax.tick_params(axis="y", labelsize=9)
    plt.tight_layout()
    plt.savefig("outputs/10_esar_ranking.png", dpi=150)
    plt.close()
    print(f"Graphique sauvegardé : outputs/10_esar_ranking.png")
    print(f"\nMadagascar classé {mdg_rank}/{n_total} en ESAR (DTP3 2024)")


# ── 4. Survey : couverture DTP3 par enquête (Record or Recall) ──────────────
def plot_mdg_surveys(df_s):
    mdg_s = df_s[
        (df_s["ISO3"] == "MDG") &
        (df_s["vaccine"] == "DTP3") &
        (df_s["evidence"] == "Record or Recall") &
        (df_s["ageInterview"] == "12-23 m")
    ].copy()
    mdg_s = mdg_s.dropna(subset=["coverage", "cohortYear"]).sort_values("cohortYear")

    fig, ax = plt.subplots(figsize=(12, 5))
    scatter = ax.scatter(mdg_s["cohortYear"], mdg_s["coverage"],
                         s=mdg_s["denominator"].fillna(500) / 50,
                         color="#D85A30", alpha=0.7, edgecolors="white", linewidth=0.5)
    ax.plot(mdg_s["cohortYear"], mdg_s["coverage"], color="#D85A30",
            linewidth=1.5, linestyle="--", alpha=0.5)

    ax.axhline(85, color="#378ADD", linestyle="--", linewidth=1, alpha=0.7,
               label="Médiane mondiale (85%)")
    ax.set_xlabel("Année de la cohorte", fontsize=11)
    ax.set_ylabel("Couverture DTP3 — Record or Recall (%)", fontsize=11)
    ax.set_title("Madagascar — DTP3 mesuré dans les enquêtes ménages (12-23 mois)",
                 fontsize=12, fontweight="bold")
    ax.set_ylim(20, 105)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    ax.text(0.02, 0.05, "Taille des points ∝ taille d'échantillon",
            transform=ax.transAxes, fontsize=8, color="gray")
    plt.tight_layout()
    plt.savefig("outputs/11_madagascar_surveys.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/11_madagascar_surveys.png")


# ── 5. Export CSV Madagascar ──────────────────────────────────────────────────
def export_mdg_csv(df, df_s):
    mdg_all = df[df["iso3"] == "MDG"]
    years_cols = ["unicef_region", "iso3", "country", "vaccine"] + \
                 [str(y) for y in range(2000, 2025)]
    mdg_all[years_cols].to_csv("outputs/madagascar_all_vaccines.csv", index=False)

    mdg_survey = df_s[df_s["ISO3"] == "MDG"]
    mdg_survey.to_csv("outputs/madagascar_surveys.csv", index=False)
    print("CSV Madagascar exportés dans outputs/")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Chargement des données...")
    df = load_wuenic(WUENIC_FILE)
    df_s = load_survey(SURVEY_FILE)

    print("Génération des analyses Madagascar...")
    plot_mdg_profile(df)
    plot_mdg_dtp3_trend(df)
    plot_esar_ranking(df)
    plot_mdg_surveys(df_s)
    export_mdg_csv(df, df_s)

    # Résumé console
    mdg = df[df["iso3"] == "MDG"].copy()
    print("\nRésumé couverture Madagascar 2024 :")
    print(mdg[["vaccine", "2024", "2019", "2015"]].set_index("vaccine").to_string())

    print("\nAnalyse Madagascar terminée.")
