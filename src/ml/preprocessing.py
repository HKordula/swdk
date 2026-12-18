import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

from src.config import DEFAULT_ON_FILE_OPTIONS

NUMERIC_FEATURES = [
    "person_age",
    "person_income",
    "person_emp_length",
    "loan_amnt",
    "loan_int_rate",
    "loan_percent_income",
    "cb_person_cred_hist_length",
]

ORDINAL_FEATURES = ["cb_person_default_on_file"]
NOMINAL_FEATURES = ["person_home_ownership", "loan_intent"]

FEATURE_COLUMNS = NUMERIC_FEATURES + ORDINAL_FEATURES + NOMINAL_FEATURES
TARGET_COLUMN = "loan_status"


def clean_credit_risk_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.drop_duplicates()

    if "person_age" in df.columns:
        df = df[(df["person_age"] >= 18) & (df["person_age"] <= 100)]
    if "person_emp_length" in df.columns:
        df.loc[(df["person_emp_length"] < 0) | (df["person_emp_length"] > 60), "person_emp_length"] = np.nan
    if "person_income" in df.columns:
        df = df[df["person_income"] > 0]
    if "loan_amnt" in df.columns:
        df = df[df["loan_amnt"] > 0]

    if "loan_amnt" in df.columns and "person_income" in df.columns:
        computed_ratio = (df["loan_amnt"] / df["person_income"]).round(4)
        if "loan_percent_income" in df.columns:
            df["loan_percent_income"] = df["loan_percent_income"].fillna(computed_ratio)
        else:
            df["loan_percent_income"] = computed_ratio

    if TARGET_COLUMN in df.columns:
        df = df.dropna(subset=[TARGET_COLUMN])
        df[TARGET_COLUMN] = df[TARGET_COLUMN].astype(int)

    return df.reset_index(drop=True)


def build_preprocessor() -> ColumnTransformer:
    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="median")),
    ])

    ordinal_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OrdinalEncoder(
            categories=[DEFAULT_ON_FILE_OPTIONS],
            handle_unknown="use_encoded_value",
            unknown_value=-1,
        )),
    ])

    nominal_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    return ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, NUMERIC_FEATURES),
            ("ord", ordinal_transformer, ORDINAL_FEATURES),
            ("nom", nominal_transformer, NOMINAL_FEATURES),
        ]
    )
