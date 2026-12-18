import json
import pandas as pd
import streamlit as st

from src.config import RULES_PATH
from src.db.repository import DecisionRepository

RISK_LABELS = {
    "Good": "Niskie",
    "Standard": "Średnie",
    "Bad": "Wysokie",
}


def render_history_view(repository: DecisionRepository) -> None:
    st.subheader("Historia ocenionych wniosków", anchor=False)
    rows = repository.get_history(limit=100)

    if not rows:
        st.info("Brak zapisanych wniosków.")
        return

    df = pd.DataFrame(rows)

    df["created_at"] = df["created_at"].astype(str).str.replace("T", " ").str.slice(0, 16)
    df["person_income"] = df["person_income"].map(lambda x: f"{x:,.0f}".replace(",", " "))
    df["loan_amnt"] = df["loan_amnt"].map(lambda x: f"{x:,.0f}".replace(",", " "))
    df["loan_percent_income"] = df["loan_percent_income"].map(lambda x: f"{x * 100:.1f}%")
    df["pd_default"] = df["pd_default"].map(lambda x: f"{x * 100:.1f}%")
    df["ml_predicted_class"] = df["ml_predicted_class"].map(lambda x: RISK_LABELS.get(x, x))
    df["analyst_decision"] = df["analyst_decision"].fillna("—")

    if "final_risk_level" in df.columns:
        df = df.drop(columns=["final_risk_level"])

    df = df.rename(
        columns={
            "evaluation_id": "ID",
            "created_at": "Data oceny",
            "person_age": "Wiek",
            "person_income": "Dochód roczny",
            "loan_amnt": "Kwota kredytu",
            "loan_percent_income": "Kredyt / dochód",
            "pd_default": "Ryzyko (PD)",
            "ml_predicted_class": "Ocena ryzyka",
            "recommendation": "Rekomendacja",
            "analyst_decision": "Decyzja analityka",
        }
    )

    st.dataframe(df, hide_index=True, width="stretch")


def render_rules_view() -> None:
    st.subheader("Baza reguł decyzyjnych", anchor=False)
    if not RULES_PATH.exists():
        st.error(f"Nie znaleziono pliku reguł: {RULES_PATH}")
        return

    with open(RULES_PATH, "r", encoding="utf-8") as f:
        rules = json.load(f)

    rows = []
    for r in rules:
        rows.append(
            {
                "ID": r.get("id", ""),
                "Priorytet": r.get("priority", ""),
                "Nazwa reguły": r.get("name", ""),
                "Korekta ryzyka": RISK_LABELS.get(r.get("override_risk"), "—"),
                "Rekomendacja": r.get("recommendation") or "—",
                "Uzasadnienie": r.get("reason", ""),
            }
        )

    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
