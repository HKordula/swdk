from dataclasses import dataclass, field, asdict
from typing import List, Optional


@dataclass
class ApplicantInput:
    person_age: int
    person_income: float
    person_home_ownership: str
    person_emp_length: float
    loan_intent: str
    loan_amnt: float
    loan_int_rate: float
    cb_person_default_on_file: str
    cb_person_cred_hist_length: int

    @property
    def loan_percent_income(self) -> float:
        if self.person_income <= 0:
            return 1.0
        return round(self.loan_amnt / self.person_income, 4)

    def to_feature_dict(self) -> dict:
        data = asdict(self)
        data["loan_percent_income"] = self.loan_percent_income
        return data


@dataclass
class MLPrediction:
    predicted_class: str      # 'Good', 'Standard', 'Bad'
    pd_default: float         # P(loan_status = 1)
    prob_repay: float         # P(loan_status = 0)


@dataclass
class TriggeredRule:
    rule_id: str
    rule_name: str
    priority: int
    reason: str
    override_risk: Optional[str] = None
    recommendation: Optional[str] = None


@dataclass
class DecisionResult:
    ml_prediction: MLPrediction
    final_risk_level: str
    recommendation: str
    loan_percent_income: float
    triggered_rules: List[TriggeredRule] = field(default_factory=list)
    evaluation_id: Optional[int] = None
