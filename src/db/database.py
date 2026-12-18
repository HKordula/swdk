import sqlite3
from pathlib import Path

from src.config import DB_PATH

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT NOT NULL,
    person_age INTEGER NOT NULL,
    person_income REAL NOT NULL,
    person_home_ownership TEXT NOT NULL,
    person_emp_length REAL NOT NULL,
    loan_intent TEXT NOT NULL,
    loan_amnt REAL NOT NULL,
    loan_int_rate REAL NOT NULL,
    loan_percent_income REAL NOT NULL,
    cb_person_default_on_file TEXT NOT NULL,
    cb_person_cred_hist_length INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    application_id INTEGER NOT NULL,
    ml_predicted_class TEXT NOT NULL,
    pd_default REAL NOT NULL,
    prob_repay REAL NOT NULL,
    final_risk_level TEXT NOT NULL,
    recommendation TEXT NOT NULL,
    analyst_decision TEXT,
    analyst_notes TEXT,
    FOREIGN KEY (application_id) REFERENCES applications(id)
);

CREATE TABLE IF NOT EXISTS rule_executions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    evaluation_id INTEGER NOT NULL,
    rule_id TEXT NOT NULL,
    rule_name TEXT NOT NULL,
    priority INTEGER NOT NULL,
    reason TEXT NOT NULL,
    FOREIGN KEY (evaluation_id) REFERENCES evaluations(id)
);
"""


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH) -> None:
    with get_connection(db_path) as conn:
        conn.executescript(SCHEMA_SQL)
