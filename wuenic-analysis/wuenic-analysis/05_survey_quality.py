"""
05_survey_quality.py
--------------------
Analyse de la qualité des données d'enquêtes ménages (survey).
- Répartition des types de preuve (evidence)
- Écart Record vs Recall : biais de mémorisation
- Taux de carnets vus (cardsSeen) par région
- Volume d'enquêtes par décennie
- Comparaison couverture selon la méthode de preuve
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

WUENIC_FILE = "data/wuenic2024rev_web-update.xlsx"
SURVEY_FILE = "data/survey-data_wuenic2024rev.xlsx"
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


def load_data(wuenic_path, survey_path):
    xl = pd.ExcelFile(wuenic_path)
    sheets = [s for s in xl.sheet_names if s != "regional_global"]
    df_w = pd.concat([pd.read_excel(wuenic_path, sheet_name=s) for s in sheets], ignore_index=True)

    df_s = pd.read_excel(survey_path, sheet_name="Data", header=1)
    iso_region = df_w[["iso3", "unicef_region"]].drop_duplicates().rename(columns={"iso3": "ISO3"})
    df_s = df_s.merge(iso_region, on="ISO3", how="left")
    return df_s


# ── 1. Répartition des types de preuve ───────────────────────────────────────
def plot_evidence_types(df):
    ev = df[df["evidence"] != "NOT USED"]["evidence"].value_counts()
    top8 = ev.head(8)
    other = ev.iloc[8:].sum()
    if other > 0:
        top8["Autres"] = other

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ["#378ADD", "#1D9E75", "#534AB7", "#D85A30",
              "#BA7517", "#0F6E56", "#993C1D", "#888780", "#AFA9EC"]
    bars = ax.barh(top8.index[::-1], top8.values[::-1],
                   color=colors[:len(top8)], height=0.6)
    for bar, val in zip(bars, top8.values[::-1]):
        pct = val / top8.sum() * 100
        ax.text(bar.get_width() + 100, bar.get_y() + bar.get_height() / 2,
                f"{val:,}  ({pct:.1f}%)", va="center", fontsize=9)
    ax.set_xlabel("Nombre d'observations", fontsize=11)
    ax.set_title("Répartition des types de preuve dans les enquêtes", fontsize=12, fontweight="bold")
    ax.tick_params(axis="y", labelsize=10)
    plt.tight_layout()
    plt.savefig("outputs/12_evidence_types.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/12_evidence_types.png")


# ── 2. Biais Record vs Recall (écart de couverture) ──────────────────────────
def plot_record_recall_gap(df):
    """
    Pour chaque groupe (pays, enquête, vaccin, tranche âge), compare
    la couverture mesurée par 'Record' seul vs 'Recall' seul.
    L'écart révèle le biais de mémorisation parentale.
    """
    keys = ["ISO3", "surveyNameProduction", "vaccine", "ageInterview", "cohortYear"]
    record = df[df["evidence"] == "Record"][keys + ["coverage"]].rename(
        columns={"coverage": "cov_record"})
    recall = df[df["evidence"] == "Recall"][keys + ["coverage"]].rename(
        columns={"coverage": "cov_recall"})

    merged = record.merge(recall, on=keys)
    merged["gap"] = merged["cov_recall"] - merged["cov_record"]
    merged = merged.dropna(subset=["gap"])

    # Distribution de l'écart
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    ax1 = axes[0]
    ax1.hist(merged["gap"], bins=40, color="#534AB7", edgecolor="white", alpha=0.85)
    ax1.axvline(merged["gap"].median(), color="#D85A30", linewidth=2,
                label=f"Médiane : {merged['gap'].median():.1f} pts")
    ax1.axvline(0, color="black", linewidth=1, linestyle="--")
    ax1.set_xlabel("Recall − Record (points %)", fontsize=11)
    ax1.set_ylabel("Fréquence", fontsize=11)
    ax1.set_title("Distribution de l'écart Recall vs Record", fontsize=11, fontweight="bold")
    ax1.legend(fontsize=9)

    # Par vaccin
    ax2 = axes[1]
    gap_by_vac = merged.groupby("vaccine")["gap"].median().sort_values()
    gap_by_vac = gap_by_vac[gap_by_vac.index.isin(
        ["BCG", "DTP1", "DTP3", "MCV1", "POL3", "HEPB3", "HIB3"])]
    colors = ["#D85A30" if v > 0 else "#1D9E75" for v in gap_by_vac]
    ax2.barh(gap_by_vac.index, gap_by_vac.values, color=colors, height=0.6)
    ax2.axvline(0, color="black", linewidth=0.8)
    ax2.set_xlabel("Médiane Recall − Record (points %)", fontsize=11)
    ax2.set_title("Biais Recall vs Record par vaccin", fontsize=11, fontweight="bold")
    ax2.tick_params(axis="y", labelsize=10)

    plt.suptitle("Biais de mémorisation : couverture Recall vs Record",
                 fontsize=13, fontweight="bold", y=1.01)
    plt.tight_layout()
    plt.savefig("outputs/13_record_recall_gap.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"Graphique sauvegardé : outputs/13_record_recall_gap.png")
    print(f"\nBiais médian global (Recall−Record) : {merged['gap'].median():.1f} points")


# ── 3. Taux de carnets vus (cardsSeen) par région ────────────────────────────
def plot_cards_seen(df):
    cards = df.dropna(subset=["cardsSeen", "unicef_region"])
    cards_region = cards.groupby("unicef_region")["cardsSeen"].mean().round(1).sort_values()
    cards_region.index = [REGION_LABELS.get(r, r) for r in cards_region.index]

    fig, ax = plt.subplots(figsize=(10, 6))
    colors = ["#D85A30" if v < 65 else "#378ADD" for v in cards_region.values]
    bars = ax.barh(cards_region.index, cards_region.values, color=colors, height=0.6)
    for bar, val in zip(bars, cards_region.values):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f"{val}%", va="center", fontsize=10)
    ax.axvline(70, color="gray", linestyle="--", linewidth=1, alpha=0.6,
               label="Seuil indicatif 70%")
    ax.set_xlabel("% d'enfants dont le carnet a été vu", fontsize=11)
    ax.set_title("Taux de carnets de vaccination vus par région", fontsize=12, fontweight="bold")
    ax.set_xlim(0, 110)
    ax.legend(fontsize=9)
    plt.tight_layout()
    plt.savefig("outputs/14_cards_seen_regions.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/14_cards_seen_regions.png")


# ── 4. Volume d'enquêtes par décennie ────────────────────────────────────────
def plot_surveys_by_decade(df):
    df["decade"] = (df["cohortYear"] // 10 * 10).astype(str) + "s"
    surveys = df.groupby("decade")["surveyNameProduction"].nunique()
    surveys = surveys[surveys.index >= "1980s"]

    fig, ax = plt.subplots(figsize=(9, 5))
    ax.bar(surveys.index, surveys.values, color="#1D9E75", edgecolor="white", width=0.6)
    for i, (decade, val) in enumerate(surveys.items()):
        ax.text(i, val + 2, str(val), ha="center", fontsize=11, fontweight="500")
    ax.set_ylabel("Nombre d'enquêtes distinctes", fontsize=11)
    ax.set_title("Volume d'enquêtes ménages par décennie — base WUENIC", fontsize=12, fontweight="bold")
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig("outputs/15_surveys_by_decade.png", dpi=150)
    plt.close()
    print("Graphique sauvegardé : outputs/15_surveys_by_decade.png")


# ── 5. Export résumé qualité ──────────────────────────────────────────────────
def export_quality_summary(df):
    summary = df.groupby(["unicef_region", "evidence"])["coverage"].agg(
        count="count", mean="mean", std="std", median="median"
    ).round(1).reset_index()
    summary.to_csv("outputs/survey_quality_summary.csv", index=False)
    print("CSV exporté : outputs/survey_quality_summary.csv")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Chargement des données...")
    df = load_data(WUENIC_FILE, SURVEY_FILE)

    print("Analyse qualité des enquêtes...")
    plot_evidence_types(df)
    plot_record_recall_gap(df)
    plot_cards_seen(df)
    plot_surveys_by_decade(df)
    export_quality_summary(df)

    # Résumé console
    print(f"\nRésumé général :")
    print(f"  Total observations : {len(df):,}")
    print(f"  Pays couverts      : {df['ISO3'].nunique()}")
    print(f"  Enquêtes uniques   : {df['surveyNameProduction'].nunique()}")
    print(f"  cardsSeen moyen    : {df['cardsSeen'].mean():.1f}%")
    print(f"  Couverture moyenne : {df['coverage'].mean():.1f}%")

    print("\nAnalyse qualité terminée.")
