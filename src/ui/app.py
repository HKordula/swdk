import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from src.engine.decision_service import DecisionService
from src.ui.form_view import render_applicant_form
from src.ui.history_view import render_history_view
from src.ui.result_view import render_decision_result

st.set_page_config(
    page_title="SWDK",
    layout="wide",
)

st.markdown(
    """
    <style>
        [data-testid="stAppViewContainer"],
        [data-testid="stApp"],
        [data-testid="stMain"],
        [data-testid="stHeader"] {
            background-color: #eef3f0 !important;
        }

        .block-container {
            max-width: 1320px;
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
        }
        footer, [data-testid="stAppDeployButton"], [data-testid="stDeployButton"] {
            display: none;
        }
        h1 {
            font-size: 1.6rem !important;
            font-weight: 600 !important;
            color: #0f5132 !important;
            margin-bottom: 0.25rem !important;
        }
        .stButton > button[kind="primary"],
        .stFormSubmitButton > button {
            background-color: #0f5132 !important;
            color: #ffffff !important;
            border: 1px solid #0f5132 !important;
            border-radius: 6px;
            font-weight: 500;
        }
        .stButton > button[kind="primary"]:hover,
        .stFormSubmitButton > button:hover {
            background-color: #0b3d26 !important;
            border-color: #0b3d26 !important;
        }
        .stProgress > div > div > div > div {
            background-color: #0f5132 !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("System Wspomagania Decyzji Kredytowych", anchor=False)


@st.cache_resource
def get_service() -> DecisionService:
    return DecisionService()


try:
    service = get_service()
except Exception as exc:
    st.error(f"Błąd systemu: {exc}")
    st.stop()

repository = service.repository

tab_eval, tab_history = st.tabs([
    "Ocena wniosku",
    "Historia decyzji",
])

with tab_eval:
    col_form, col_result = st.columns([1.2, 1], gap="large")

    with col_form:
        applicant = render_applicant_form()
        if applicant is not None:
            try:
                st.session_state["last_applicant"] = applicant
                st.session_state["last_result"] = service.evaluate_application(applicant, save=False)
                st.session_state["decision_saved"] = False
            except FileNotFoundError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Wystąpił błąd podczas oceny wniosku: {exc}")

    with col_result:
        if "last_result" in st.session_state and "last_applicant" in st.session_state:
            render_decision_result(
                st.session_state["last_result"],
                st.session_state["last_applicant"],
                service,
            )
        else:
            st.markdown(
                """
                <div style="
                    border: 1px solid rgba(128, 128, 128, 0.25);
                    border-left: 4px solid rgba(128, 128, 128, 0.35);
                    background-color: var(--secondary-background-color);
                    padding: 12px 16px;
                    border-radius: 6px;
                    margin-bottom: 0.75rem;
                ">
                    <div style="font-size: 0.8rem; opacity: 0.75;">Rekomendacja systemu</div>
                    <div style="font-size: 1.05rem; font-weight: 600;">—</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            with st.container(border=True):
                m1, m2 = st.columns(2)
                m1.metric("Ocena modelu", "—")
                m2.metric("Kredyt / dochód", "—")

                st.markdown("Prawdopodobieństwo spłaty: **—**")
                st.progress(0.0)

                st.markdown("Prawdopodobieństwo niespłacenia (PD): **—**")
                st.progress(0.0)

                st.caption("Progi PD: < 20% Niskie | 20%–50% Średnie | >= 50% Wysokie")

            with st.container(border=True):
                st.markdown("**Decyzja końcowa analityka**")
                st.text_area(
                    "Uwagi",
                    placeholder="Uwagi analityka...",
                    label_visibility="collapsed",
                    height=115,
                    disabled=True,
                )
                c1, c2 = st.columns([1.2, 1])
                with c1:
                    st.selectbox(
                        "Decyzja",
                        ["Zatwierdzono", "Warunkowo zatwierdzono", "Odrzucono"],
                        label_visibility="collapsed",
                        disabled=True,
                    )
                with c2:
                    st.button("Zapisz decyzję", width="stretch", disabled=True)

with tab_history:
    render_history_view(repository)
