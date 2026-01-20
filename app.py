# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
import pandas as pd
import altair as alt
import streamlit as st

from src.i18n import DEFAULT_LOCALE, LOCALE_LABELS, t, localize_action, localize_reason_codes, localize_tier
from src.mock_data import generate_mock_shifts, make_template_csv
from src.schema import field_specs, standardize_columns
from src.quality import run_quality_checks
from src.scoring import score_shifts, make_action_list
from src.reporting import build_audit_trail, audit_trail_to_bytes, dataframe_to_csv_bytes, make_zip_bytes, make_pdf_briefing_note


APP_ID = "westrock"
SCORING_VERSION = "v0.1"


def k(page: str, name: str) -> str:
    return f"{APP_ID}__{page}__{name}"


def _localize_display(df: pd.DataFrame, locale: str) -> pd.DataFrame:
    out = df.copy()
    if "risk_tier" in out.columns:
        out["risk_tier"] = out["risk_tier"].map(lambda x: localize_tier(str(x), locale))
    if "recommended_action" in out.columns:
        out["recommended_action"] = out["recommended_action"].map(lambda x: localize_action(str(x), locale))
    if "reason_codes" in out.columns:
        out["reason_codes"] = out["reason_codes"].map(lambda x: localize_reason_codes(str(x), locale))
    return out


def _kpis(df_scored: pd.DataFrame) -> dict:
    n = len(df_scored)
    crit = int((df_scored.get("risk_tier", "") == "Critique").sum()) if n else 0
    high = int(df_scored.get("risk_tier", "").isin(["Élevé", "Critique"]).sum()) if n else 0
    gaps = int((pd.to_numeric(df_scored.get("headcount_gap"), errors="coerce").fillna(0) > 0).sum()) if n else 0
    avg_score = float(pd.to_numeric(df_scored.get("risk_score"), errors="coerce").mean()) if n else 0
    return {
        "records": n,
        "coverage gaps": gaps,
        "high/critical": high,
        "critical": crit,
        "avg score": f"{avg_score:,.1f}",
    }


def main():
    st.set_page_config(page_title="Westrock MVP", layout="wide")

    locale = st.sidebar.selectbox(
        t(DEFAULT_LOCALE, "sidebar_language"),
        options=list(LOCALE_LABELS.keys()),
        format_func=lambda x: LOCALE_LABELS.get(x, x),
        index=list(LOCALE_LABELS.keys()).index(DEFAULT_LOCALE),
        key=k("sidebar", "locale"),
    )
    presenter = st.sidebar.toggle(t(locale, "sidebar_mode"), value=True, key=k("sidebar", "presenter"))

    st.title(t(locale, "app_title"))

    tabs = st.tabs(t(locale, "tabs"))

    if "df_raw" not in st.session_state:
        st.session_state["df_raw"] = generate_mock_shifts(n_days=28, seed=7)
        st.session_state["data_source"] = "synthetic"

    # Precompute
    df_raw = st.session_state.get("df_raw")
    df_std, rename_map = standardize_columns(df_raw)
    df_scored = score_shifts(df_std)

    # --- Tab 0 Home ---
    with tabs[0]:
        st.subheader(t(locale, "kpi_title"))
        kpis = _kpis(df_scored)
        c = st.columns(5)
        for i, (kpi, val) in enumerate(kpis.items()):
            c[i].metric(str(kpi), val)

        al = make_action_list(df_scored, top_n=80)
        top_actions = al["recommended_action"].value_counts().head(5).to_dict() if len(al) else {}

        st.markdown("#### Top actions")
        if top_actions:
            show = pd.DataFrame({"action": list(top_actions.keys()), "count": list(top_actions.values())})
            show["action"] = show["action"].map(lambda x: localize_action(str(x), locale))
            st.dataframe(show, use_container_width=True, height=220)

        note_title = "Note de service — Risque couverture de quarts" if locale != "en" else "Briefing note — Shift coverage risk"
        note_sub = "Démo MVP (données synthétiques) — score explicable, tableau de bord et actions." if locale != "en" else "MVP demo (synthetic data) — explainable score, dashboard and actions."
        pdf = make_pdf_briefing_note(
            locale=locale,
            title=note_title,
            subtitle=note_sub,
            as_of=f"Date: {date.today().isoformat()}",
            kpis={str(k): str(v) for k, v in kpis.items()},
            top_actions=[(localize_action(a, locale), int(c)) for a, c in top_actions.items()],
            plan_30_60_90=[
                ("30 jours" if locale != "en" else "30 days", ["Valider définitions (coverage/qualif)", "Brancher un export (ERP/temps)", "Calibrer seuils" ]),
                ("60 jours" if locale != "en" else "60 days", ["Suivi formation & qualification", "Standardiser reporting quart", "Boucle d'amélioration continue"]),
                ("90 jours" if locale != "en" else "90 days", ["Automatisation exports", "Intégrer maintenance/downtime", "KPI fiabilisés (audit-ready)"])
            ],
            disclaimer=t(locale, "disclaimer"),
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            st.download_button(t(locale, "download_briefing"), data=pdf, file_name=("westrock_note.pdf" if locale != "en" else "westrock_briefing.pdf"), mime="application/pdf", key=k("home", "brief"))

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"top_n": 80},
        )
        pack = make_zip_bytes({
            "prioritized_shifts.csv": dataframe_to_csv_bytes(_localize_display(al, locale)),
            "audit_trail.json": audit_trail_to_bytes(audit),
        })
        with c2:
            st.download_button(t(locale, "download_pack"), data=pack, file_name="westrock_pack.zip", mime="application/zip", key=k("home", "pack"))

        if presenter:
            st.info(f"**{t(locale, 'talk_track')}**: Je transforme un problème quotidien (couverture, qualification, overtime) en décisions claires et traçables — très utile en contexte industriel." )

    # --- Tab 1 Data ---
    with tabs[1]:
        st.markdown("### Data")
        c1, c2 = st.columns([1, 2])
        with c1:
            st.markdown(f"**{t(locale, 'data_generate')}**")
            n_days = st.slider("Days", 14, 90, 28, 7, key=k("data", "n_days"))
            seed = st.number_input("Seed", min_value=0, max_value=9999, value=7, step=1, key=k("data", "seed"))
            if st.button("Generate", key=k("data", "btn_gen")):
                st.session_state["df_raw"] = generate_mock_shifts(n_days=int(n_days), seed=int(seed))
                st.session_state["data_source"] = "synthetic"
                st.rerun()

            st.markdown(f"**{t(locale, 'download_template')}**")
            tmpl = make_template_csv()
            st.download_button(t(locale, "download_template"), data=tmpl.to_csv(index=False).encode("utf-8"), file_name="template_shift_coverage.csv", mime="text/csv", key=k("data", "tmpl"))

            up = st.file_uploader(t(locale, "data_upload"), type=["csv"], key=k("data", "uploader"))
            if up is not None:
                df_u = pd.read_csv(up)
                st.session_state["df_raw"] = df_u
                st.session_state["data_source"] = "uploaded_csv"
                st.rerun()

        with c2:
            st.markdown("**Preview**")
            st.dataframe(df_raw.head(30), use_container_width=True)

        st.markdown("**Data dictionary**")
        specs = field_specs()
        dd = pd.DataFrame({"field": list(specs.keys()), "description": list(specs.values())})
        st.dataframe(dd, use_container_width=True, height=260)

    # --- Tab 2 Quality ---
    with tabs[2]:
        st.subheader(t(locale, "dq_title"))
        summary, issues = run_quality_checks(df_std)
        st.markdown("#### Summary")
        st.dataframe(summary, use_container_width=True)
        st.markdown("#### Issues")
        st.dataframe(issues, use_container_width=True, height=320)

    # --- Tab 3 Dashboard ---
    with tabs[3]:
        st.markdown(f"### {t(locale, 'dash_trend')}")
        tmp = df_scored.copy()
        tmp["date"] = pd.to_datetime(tmp["date"], errors="coerce")
        tmp["week"] = tmp["date"].dt.to_period("W").astype(str)
        wk = tmp.groupby("week", as_index=False)["risk_score"].mean()
        ch = alt.Chart(wk).mark_line(point=True).encode(x="week:N", y="risk_score:Q")
        st.altair_chart(ch, use_container_width=True)

        st.markdown(f"### {t(locale, 'dash_matrix')}")
        latest = tmp["date"].max()
        day = tmp[tmp["date"] == latest]
        pivot = day.pivot_table(index="role", columns="shift", values="headcount_gap", aggfunc="sum", fill_value=0)
        st.dataframe(pivot, use_container_width=True)

    # --- Tab 4 Triage ---
    with tabs[4]:
        st.markdown(f"### {t(locale, 'triage_filters')}")
        c1, c2 = st.columns([1, 1])
        with c1:
            min_score = st.slider(t(locale, "triage_min_score"), 0, 100, 50, 5, key=k("triage", "min_score"))
        with c2:
            top_n = st.slider(t(locale, "triage_topn"), 10, 300, 60, 10, key=k("triage", "top_n"))

        df_f = df_scored[pd.to_numeric(df_scored["risk_score"], errors="coerce").fillna(0) >= min_score]
        al = make_action_list(df_f, top_n=int(top_n))

        st.dataframe(_localize_display(al, locale), use_container_width=True, height=420)

        audit = build_audit_trail(
            dataset_source=st.session_state.get("data_source", "unknown"),
            n_rows=len(df_scored),
            columns=list(df_scored.columns),
            scoring_version=SCORING_VERSION,
            params={"min_score": int(min_score), "top_n": int(top_n)},
        )
        cA, cB = st.columns([1, 1])
        with cA:
            st.download_button(t(locale, "triage_download_csv"), data=dataframe_to_csv_bytes(_localize_display(al, locale)), file_name="westrock_triage.csv", mime="text/csv", key=k("triage", "csv"))
        with cB:
            st.download_button(t(locale, "triage_download_audit"), data=audit_trail_to_bytes(audit), file_name="westrock_audit_trail.json", mime="application/json", key=k("triage", "audit"))

    # --- Tab 5 Scenario ---
    with tabs[5]:
        st.subheader(t(locale, "scenario_title"))
        absence_mult = st.slider(t(locale, "scenario_absence"), 0.7, 1.5, 1.0, 0.05, key=k("scenario", "abs"))
        qual_boost = st.slider(t(locale, "scenario_training"), 0.0, 0.3, 0.1, 0.05, key=k("scenario", "qual"))

        scen = df_std.copy()
        # simulate absence → reduce present
        scen["present_headcount"] = (pd.to_numeric(scen["present_headcount"], errors="coerce").fillna(0) / absence_mult).round().clip(lower=0)
        scen["qualified_present"] = (pd.to_numeric(scen["qualified_present"], errors="coerce").fillna(0) * (1.0 + qual_boost)).round()
        scen["qualified_present"] = scen[["qualified_present", "present_headcount"]].min(axis=1)

        scen_scored = score_shifts(scen)

        k1 = _kpis(df_scored)
        k2 = _kpis(scen_scored)
        st.markdown("#### Baseline vs Scenario")
        st.write({"baseline": k1, "scenario": k2})

        if presenter:
            st.info("Ajuste ces leviers pour discuter capacité, absentéisme, et temps de formation — sans exiger de données confidentielles.")


if __name__ == "__main__":
    main()
