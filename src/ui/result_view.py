import streamlit as st

from src.engine.decision_service import DecisionService
from src.schemas import ApplicantInput, DecisionResult

RISK_LABELS = {
    "Good": "Niskie",
    "Standard": "Średnie",
    "Bad": "Wysokie",
}

STATUS_BORDER = {
    "Good": "#15803d",
    "Standard": "#b45309",
    "Bad": "#b91c1c",
}


def render_decision_result(
    result: DecisionResult,
    applicant: ApplicantInput,
    service: DecisionService,
) -> None:
    ml_class = result.ml_prediction.predicted_class
    border_color = STATUS_BORDER.get(ml_class, "#0f5132")

    st.markdown(
        f"""
        <div style="
            border: 1px solid rgba(128, 128, 128, 0.25);
            border-left: 4px solid {border_color};
            background-color: var(--secondary-background-color);
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 0.75rem;
        ">
            <div style="font-size: 0.8rem; opacity: 0.75;">Rekomendacja systemu</div>
            <div style="font-size: 1.05rem; font-weight: 600;">{result.recommendation}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        m1, m2 = st.columns(2)
        m1.metric("Ocena modelu", RISK_LABELS.get(ml_class, ml_class))
        m2.metric("Kredyt / dochód", f"{result.loan_percent_income * 100:.1f}%")

        pd_pct = round(result.ml_prediction.pd_default * 100, 1)
        repay_pct = round(100.0 - pd_pct, 1)

        st.markdown(f"Prawdopodobieństwo spłaty: **{repay_pct:.1f}%**")
        st.progress(min(max(repay_pct / 100.0, 0.0), 1.0))

        st.markdown(f"Prawdopodobieństwo niespłacenia (PD): **{pd_pct:.1f}%**")
        st.progress(min(max(pd_pct / 100.0, 0.0), 1.0))

        st.caption("Progi PD: < 20% Niskie | 20%–50% Średnie | >= 50% Wysokie")

    with st.container(border=True):
        st.markdown("**Decyzja końcowa analityka**")
        is_saved = st.session_state.get("decision_saved", False)

        notes = st.text_area(
            "Uwagi (opcjonalnie)",
            placeholder="Uwagi analityka...",
            label_visibility="collapsed",
            height=115,
            disabled=is_saved,
        )
        c1, c2 = st.columns([1.2, 1])
        with c1:
            decision = st.selectbox(
                "Decyzja",
                ["Zatwierdzono", "Warunkowo zatwierdzono", "Odrzucono"],
                label_visibility="collapsed",
                disabled=is_saved,
            )
        with c2:
            btn_label = "Zapisano" if is_saved else "Zapisz decyzję"
            if st.button(btn_label, type="primary", width="stretch", disabled=is_saved):
                saved = service.evaluate_application(applicant, save=True)
                service.repository.update_analyst_decision(saved.evaluation_id, decision, notes)
                st.session_state["last_result"] = saved
                st.session_state["decision_saved"] = True
                st.rerun()
