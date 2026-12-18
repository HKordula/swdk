from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from src.config import DB_PATH
from src.db.database import get_connection, init_db
from src.schemas import ApplicantInput, DecisionResult


class DecisionRepository:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = Path(db_path)
        init_db(self.db_path)

    def save_decision(self, applicant: ApplicantInput, result: DecisionResult) -> int:
        now_iso = datetime.now().isoformat(timespec="seconds")

        with get_connection(self.db_path) as conn:
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO applications (
                    created_at, person_age, person_income, person_home_ownership,
                    person_emp_length, loan_intent, loan_amnt,
                    loan_int_rate, loan_percent_income, cb_person_default_on_file,
                    cb_person_cred_hist_length
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now_iso,
                    applicant.person_age,
                    applicant.person_income,
                    applicant.person_home_ownership,
                    applicant.person_emp_length,
                    applicant.loan_intent,
                    applicant.loan_amnt,
                    applicant.loan_int_rate,
                    applicant.loan_percent_income,
                    applicant.cb_person_default_on_file,
                    applicant.cb_person_cred_hist_length,
                ),
            )
            application_id = cur.lastrowid

            cur.execute(
                """
                INSERT INTO evaluations (
                    application_id, ml_predicted_class, pd_default, prob_repay,
                    final_risk_level, recommendation
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    application_id,
                    result.ml_prediction.predicted_class,
                    result.ml_prediction.pd_default,
                    result.ml_prediction.prob_repay,
                    result.final_risk_level,
                    result.recommendation,
                ),
            )
            evaluation_id = cur.lastrowid

            for rule in result.triggered_rules:
                cur.execute(
                    """
                    INSERT INTO rule_executions (
                        evaluation_id, rule_id, rule_name, priority, reason
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        evaluation_id,
                        rule.rule_id,
                        rule.rule_name,
                        rule.priority,
                        rule.reason,
                    ),
                )
            conn.commit()
            return int(evaluation_id)

    def update_analyst_decision(self, evaluation_id: int, decision: str, notes: str = "") -> None:
        with get_connection(self.db_path) as conn:
            conn.execute(
                """
                UPDATE evaluations
                SET analyst_decision = ?, analyst_notes = ?
                WHERE id = ?
                """,
                (decision, notes, evaluation_id),
            )
            conn.commit()

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        with get_connection(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT
                    e.id AS evaluation_id,
                    a.created_at,
                    a.person_age,
                    a.person_income,
                    a.loan_amnt,
                    a.loan_percent_income,
                    e.pd_default,
                    e.ml_predicted_class,
                    e.final_risk_level,
                    e.recommendation,
                    e.analyst_decision
                FROM evaluations e
                JOIN applications a ON a.id = e.application_id
                ORDER BY e.id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
            return [dict(row) for row in rows]
