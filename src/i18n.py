# -*- coding: utf-8 -*-
from __future__ import annotations

DEFAULT_LOCALE = "fr_qc"

LOCALE_LABELS = {"fr_qc": "FR‑QC", "fr": "FR", "en": "EN"}

STRINGS = {
    "fr_qc": {
        "app_title": "Smurfit Westrock — Couverture de quarts & formation (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité & contrôles",
            "3) Tableau de bord",
            "4) Triage & actions",
            "5) Scénarios (what‑if)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Générer données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le gabarit CSV",
        "dq_title": "Contrôles de qualité",
        "dash_matrix": "Matrice de couverture (dernier jour)",
        "dash_trend": "Risque moyen (par semaine)",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "scenario_title": "Mode scénario",
        "scenario_absence": "Multiplicateur d'absences",
        "scenario_training": "Boost qualification (formation)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré selon vos politiques.",
        "talk_track": "Ce que tu peux dire",
    },
    "fr": {
        "app_title": "Smurfit Westrock — Couverture des équipes et formation (MVP)",
        "sidebar_language": "Langue",
        "sidebar_mode": "Mode présentation (entretien)",
        "tabs": [
            "0) Accueil — démo entretien",
            "1) Données",
            "2) Qualité et contrôles",
            "3) Tableau de bord",
            "4) Triage et actions",
            "5) Scénarios (what‑if)",
        ],
        "kpi_title": "Aperçu exécutif",
        "download_briefing": "Télécharger — Note de service (PDF)",
        "download_pack": "Télécharger — Pack (ZIP)",
        "data_generate": "Générer des données synthétiques",
        "data_upload": "Importer un CSV",
        "download_template": "Télécharger le modèle CSV",
        "dq_title": "Contrôles de qualité",
        "dash_matrix": "Matrice de couverture (dernier jour)",
        "dash_trend": "Risque moyen (par semaine)",
        "triage_filters": "Filtres",
        "triage_topn": "Top N",
        "triage_min_score": "Score minimum",
        "triage_download_csv": "Télécharger — liste priorisée (CSV)",
        "triage_download_audit": "Télécharger — audit trail (JSON)",
        "scenario_title": "Mode scénario",
        "scenario_absence": "Multiplicateur d'absences",
        "scenario_training": "Boost qualification (formation)",
        "disclaimer": "Démo sur données synthétiques. Le score est un outil d'aide à la décision et doit être calibré selon vos politiques.",
        "talk_track": "Ce que vous pouvez dire",
    },
    "en": {
        "app_title": "Smurfit Westrock — Shift coverage & training (MVP)",
        "sidebar_language": "Language",
        "sidebar_mode": "Presenter mode (interview)",
        "tabs": [
            "0) Home — interview demo",
            "1) Data",
            "2) Data quality & controls",
            "3) Dashboard",
            "4) Triage & actions",
            "5) Scenarios (what‑if)",
        ],
        "kpi_title": "Executive snapshot",
        "download_briefing": "Download — Briefing note (PDF)",
        "download_pack": "Download — Pack (ZIP)",
        "data_generate": "Generate synthetic data",
        "data_upload": "Upload a CSV",
        "download_template": "Download CSV template",
        "dq_title": "Data quality checks",
        "dash_matrix": "Coverage matrix (latest day)",
        "dash_trend": "Average risk (weekly)",
        "triage_filters": "Filters",
        "triage_topn": "Top N",
        "triage_min_score": "Minimum score",
        "triage_download_csv": "Download — prioritized list (CSV)",
        "triage_download_audit": "Download — audit trail (JSON)",
        "scenario_title": "Scenario mode",
        "scenario_absence": "Absence multiplier",
        "scenario_training": "Qualification boost (training)",
        "disclaimer": "Demo uses synthetic data. The score is decision support and must be calibrated with your policy.",
        "talk_track": "Talk track",
    },
}


def t(locale: str, key: str):
    loc = locale if locale in STRINGS else DEFAULT_LOCALE
    return STRINGS.get(loc, {}).get(key) or STRINGS["en"].get(key) or key


def localize_action(code: str, locale: str) -> str:
    mapping = {
        "fr_qc": {
            "add_coverage": "Ajouter de la couverture (affectation / remplacement)",
            "reassign_qualified": "Réaffecter du personnel qualifié",
            "reduce_overtime": "Réduire overtime / fatigue",
            "accelerate_training": "Accélérer formation / qualification",
            "review_incident": "Revoir incidents / near‑miss",
            "monitor": "Surveiller",
        },
        "fr": {
            "add_coverage": "Ajouter de la couverture",
            "reassign_qualified": "Réaffecter du personnel qualifié",
            "reduce_overtime": "Réduire les heures supplémentaires",
            "accelerate_training": "Accélérer la formation",
            "review_incident": "Revoir les incidents / near‑miss",
            "monitor": "Surveiller",
        },
        "en": {
            "add_coverage": "Add coverage (assignment / replacement)",
            "reassign_qualified": "Reassign qualified staff",
            "reduce_overtime": "Reduce overtime / fatigue",
            "accelerate_training": "Accelerate training / qualification",
            "review_incident": "Review incidents / near-misses",
            "monitor": "Monitor",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return mapping[loc].get(str(code), str(code))


def localize_tier(value: str, locale: str) -> str:
    if locale == "en":
        return {"Faible": "Low", "Moyen": "Medium", "Élevé": "High", "Critique": "Critical"}.get(value, value)
    return value


def localize_reason_codes(value: str, locale: str) -> str:
    if not value or value == "—":
        return "—"
    codes = [c.strip() for c in str(value).split(";") if c.strip()]
    mapping = {
        "fr_qc": {
            "HEADCOUNT_GAP": "Écart d'effectif",
            "LOW_QUAL_RATIO": "Faible ratio qualifié",
            "OVERTIME_HIGH": "Overtime élevé",
            "INCIDENT_FLAG": "Signal incident/near‑miss",
            "TRAINING_GAP": "Écart formation",
        },
        "fr": {
            "HEADCOUNT_GAP": "Écart d'effectif",
            "LOW_QUAL_RATIO": "Faible ratio qualifié",
            "OVERTIME_HIGH": "Heures supplémentaires élevées",
            "INCIDENT_FLAG": "Signal incident/near‑miss",
            "TRAINING_GAP": "Écart de formation",
        },
        "en": {
            "HEADCOUNT_GAP": "Headcount gap",
            "LOW_QUAL_RATIO": "Low qualified ratio",
            "OVERTIME_HIGH": "High overtime",
            "INCIDENT_FLAG": "Incident/near-miss signal",
            "TRAINING_GAP": "Training gap",
        },
    }
    loc = locale if locale in mapping else "fr_qc"
    return "; ".join([mapping[loc].get(c, c) for c in codes])
