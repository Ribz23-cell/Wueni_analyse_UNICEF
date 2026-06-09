"""
01_exploration.py
-----------------
Chargement et exploration initiale des deux fichiers WUENIC 2024.
Objectif : comprendre la structure, les dimensions, les types de données
et la qualité globale avant toute analyse.
"""

import pandas as pd
import os

# ── Chemins ──────────────────────────────────────────────────────────────────
WUENIC_FILE = "data/wuenic2024rev_web-update.xlsx"
SURVEY_FILE = "data/survey-data_wuenic2024rev.xlsx"
os.makedirs("outputs", exist_ok=True)


# ── 1. Chargement WUENIC ─────────────────────────────────────────────────────
def load_wuenic(filepath):
    """
    Charge et consolide toutes les feuilles vaccin en un seul DataFrame.
    La feuille 'regional_global' est chargée séparément.
    """
    xl = pd.ExcelFile(filepath)
    vaccine_sheets = [s for s in xl.sheet_names if s != "regional_global"]

    frames = []
    for sheet in vaccine_sheets:
        df = pd.read_excel(filepath, sheet_name=sheet)
        frames.append(df)

    df_countries = pd.concat(frames, ignore_index=True)
    df_regional = pd.read_excel(filepath, sheet_name="regional_global")

    return df_countries, df_regional, vaccine_sheets


# ── 2. Chargement Survey ─────────────────────────────────────────────────────
def load_survey(filepath):
    """
    Charge le fichier d'enquêtes. La vraie ligne d'en-têtes est en ligne 2
    (index 1), donc on passe header=1.
    """
    df = pd.read_excel(filepath, sheet_name="Data", header=1)
    return df


# ── 3. Rapport d'exploration ─────────────────────────────────────────────────
def explore_wuenic(df, sheets):
    print("=" * 60)
    print("FICHIER 1 : WUENIC — Estimations nationales")
    print("=" * 60)
    print(f"Dimensions       : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")
    print(f"Pays uniques     : {df['country'].nunique()}")
    print(f"Vaccins          : {df['vaccine'].nunique()} ({', '.join(sorted(df['vaccine'].unique()))})")
    print(f"Régions UNICEF   : {', '.join(sorted(df['unicef_region'].unique()))}")
    print(f"Années couvertes : 1980 – 2024")
    print(f"\nValeurs manquantes par colonne :")

    year_cols = [c for c in df.columns if str(c).isdigit()]
    missing = df[year_cols].isnull().sum()
    pct = (missing / len(df) * 100).round(1)
    summary = pd.DataFrame({"manquants": missing, "%": pct})
    print(summary[summary["manquants"] > 0].head(10).to_string())


def explore_survey(df):
    print("\n" + "=" * 60)
    print("FICHIER 2 : SURVEY — Données enquêtes ménages")
    print("=" * 60)
    print(f"Dimensions        : {df.shape[0]:,} lignes × {df.shape[1]} colonnes")
    print(f"Pays uniques      : {df['ISO3'].nunique()}")
    print(f"Enquêtes uniques  : {df['surveyNameProduction'].nunique()}")
    print(f"Période (cohorte) : {df['cohortYear'].min()} – {df['cohortYear'].max()}")
    print(f"Vaccins suivis    : {df['vaccine'].nunique()}")

    print(f"\nValeurs manquantes :")
    missing = df.isnull().sum()
    pct = (missing / len(df) * 100).round(1)
    summary = pd.DataFrame({"manquants": missing, "%": pct})
    print(summary[summary["manquants"] > 0].to_string())

    print(f"\nTypes d'evidence (source de preuve) :")
    print(df["evidence"].value_counts().head(8).to_string())

    print(f"\nTranches d'âge interview :")
    print(df["ageInterview"].value_counts().head(8).to_string())


def export_data_dict(df_w, df_s):
    """Exporte un dictionnaire de données CSV pour référence."""
    dict_wuenic = pd.DataFrame({
        "colonne": df_w.columns,
        "type": df_w.dtypes.values,
        "exemple": [str(df_w[c].dropna().iloc[0]) if df_w[c].notna().any() else "NA"
                    for c in df_w.columns],
        "manquants_%": [(df_w[c].isnull().sum() / len(df_w) * 100).round(1)
                        for c in df_w.columns]
    })
    dict_wuenic.to_csv("outputs/dict_wuenic.csv", index=False)

    dict_survey = pd.DataFrame({
        "colonne": df_s.columns,
        "type": df_s.dtypes.values,
        "exemple": [str(df_s[c].dropna().iloc[0]) if df_s[c].notna().any() else "NA"
                    for c in df_s.columns],
        "manquants_%": [(df_s[c].isnull().sum() / len(df_s) * 100).round(1)
                        for c in df_s.columns]
    })
    dict_survey.to_csv("outputs/dict_survey.csv", index=False)
    print("\nDictionnaires de données exportés dans outputs/")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Chargement des fichiers...")
    df_w, df_rg, sheets = load_wuenic(WUENIC_FILE)
    df_s = load_survey(SURVEY_FILE)

    explore_wuenic(df_w, sheets)
    explore_survey(df_s)
    export_data_dict(df_w, df_s)

    print("\nExploration terminée.")
