import streamlit as st

from src.schemas import ApplicantInput

HOME_OWNERSHIP_OPTIONS = {
    "Własność": "OWN",
    "Kredyt hipoteczny": "MORTGAGE",
    "Wynajem": "RENT",
    "Inny": "OTHER",
}

LOAN_INTENT_OPTIONS = {
    "Remont / modernizacja": "HOMEIMPROVEMENT",
    "Konsolidacja zadłużenia": "DEBTCONSOLIDATION",
    "Edukacja": "EDUCATION",
    "Wydatki medyczne": "MEDICAL",
    "Cele osobiste": "PERSONAL",
    "Działalność / inwestycja": "VENTURE",
}

DEFAULT_HISTORY_OPTIONS = {
    "Nie": "N",
    "Tak": "Y",
}

PRESETS = {
    "Niskie": {
        "person_age": 32,
        "person_income": 65000.0,
        "person_home_ownership": "Kredyt hipoteczny",
        "person_emp_length": 6.0,
        "loan_intent": "Remont / modernizacja",
        "loan_amnt": 12000.0,
        "loan_int_rate": 10.5,
        "cb_person_default_on_file": "Nie",
        "cb_person_cred_hist_length": 7,
    },
    "Średnie": {
        "person_age": 29,
        "person_income": 54000.0,
        "person_home_ownership": "Wynajem",
        "person_emp_length": 4.0,
        "loan_intent": "Konsolidacja zadłużenia",
        "loan_amnt": 14000.0,
        "loan_int_rate": 14.0,
        "cb_person_default_on_file": "Nie",
        "cb_person_cred_hist_length": 5,
    },
        "Wysokie": {
        "person_age": 29,
        "person_income": 48000.0,
        "person_home_ownership": "Wynajem",
        "person_emp_length": 4.0,
        "loan_intent": "Konsolidacja zadłużenia",
        "loan_amnt": 14000.0,
        "loan_int_rate": 15.0,
        "cb_person_default_on_file": "Tak",
        "cb_person_cred_hist_length": 5,
    },
}

def render_applicant_form() -> ApplicantInput | None:
    preset_name = st.radio(
        "Profil testowy",
        list(PRESETS.keys()),
        horizontal=True,
    )
    p = PRESETS[preset_name]

    home_keys = list(HOME_OWNERSHIP_OPTIONS.keys())
    intent_keys = list(LOAN_INTENT_OPTIONS.keys())
    default_keys = list(DEFAULT_HISTORY_OPTIONS.keys())

    with st.form("credit_application_form"):
        with st.container(border=True):
            st.markdown("**1. Dane klienta**")
            c1, c2 = st.columns(2)
            with c1:
                person_age = st.number_input("Wiek klienta", min_value=18, max_value=100, value=int(p["person_age"]), step=1)
                person_income = st.number_input("Dochód roczny", min_value=1000.0, value=float(p["person_income"]), step=1000.0, format="%.2f")
                person_emp_length = st.number_input("Staż zatrudnienia (lata)", min_value=0.0, max_value=60.0, value=float(p["person_emp_length"]), step=0.5, format="%.2f")
            with c2:
                home_label = st.selectbox("Status mieszkaniowy", home_keys, index=home_keys.index(p["person_home_ownership"]))
                cred_hist = st.number_input("Długość historii kredytowej (lata)", min_value=0, max_value=60, value=int(p["cb_person_cred_hist_length"]), step=1)
                default_label = st.selectbox("Wcześniejsza niewypłacalność w historii", default_keys, index=default_keys.index(p["cb_person_default_on_file"]))

        with st.container(border=True):
            st.markdown("**2. Parametry wnioskowanego kredytu**")
            k1, k2, k3 = st.columns([1.25, 0.9, 1.35])
            with k1:
                loan_amnt = st.number_input("Kwota kredytu", min_value=500.0, value=float(p["loan_amnt"]), step=500.0, format="%.2f")
            with k2:
                loan_int_rate = st.number_input("Oprocentowanie (%)", min_value=1.0, max_value=40.0, value=float(p["loan_int_rate"]), step=0.25, format="%.2f")
            with k3:
                intent_label = st.selectbox("Cel kredytu", intent_keys, index=intent_keys.index(p["loan_intent"]))

        submitted = st.form_submit_button("Oceń wniosek", width="stretch")

    if not submitted:
        return None

    return ApplicantInput(
        person_age=int(person_age),
        person_income=float(person_income),
        person_home_ownership=HOME_OWNERSHIP_OPTIONS[home_label],
        person_emp_length=float(person_emp_length),
        loan_intent=LOAN_INTENT_OPTIONS[intent_label],
        loan_amnt=float(loan_amnt),
        loan_int_rate=float(loan_int_rate),
        cb_person_default_on_file=DEFAULT_HISTORY_OPTIONS[default_label],
        cb_person_cred_hist_length=int(cred_hist),
    )
