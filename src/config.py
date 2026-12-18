from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
ARTIFACTS_DIR = BASE_DIR / "artifacts"

RAW_DATA_PATH = DATA_DIR / "credit_risk_dataset.csv"
MODEL_PATH = ARTIFACTS_DIR / "model_pipeline.joblib"
RULES_PATH = ARTIFACTS_DIR / "rules.json"
DB_PATH = BASE_DIR / "credit_risk_dss.db"

# Progi prawdopodobieństwa niespłacenia
PD_LOW_THRESHOLD = 0.20
PD_HIGH_THRESHOLD = 0.50

HOME_OWNERSHIP_OPTIONS = ["RENT", "MORTGAGE", "OWN", "OTHER"]
LOAN_INTENT_OPTIONS = [
    "PERSONAL",
    "EDUCATION",
    "MEDICAL",
    "VENTURE",
    "HOMEIMPROVEMENT",
    "DEBTCONSOLIDATION",
]
DEFAULT_ON_FILE_OPTIONS = ["N", "Y"]
