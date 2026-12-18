from typing import Optional

from src.db.repository import DecisionRepository
from src.engine.rule_engine import ForwardChainingRuleEngine
from src.ml.predictor import CreditRiskPredictor
from src.schemas import ApplicantInput, DecisionResult


class DecisionService:

    def __init__(
        self,
        predictor: Optional[CreditRiskPredictor] = None,
        rule_engine: Optional[ForwardChainingRuleEngine] = None,
        repository: Optional[DecisionRepository] = None,
    ):
        self.predictor = predictor or CreditRiskPredictor()
        self.rule_engine = rule_engine or ForwardChainingRuleEngine()
        self.repository = repository or DecisionRepository()

    def evaluate_application(self, applicant: ApplicantInput, save: bool = True) -> DecisionResult:
        ml_prediction = self.predictor.predict(applicant)

        facts = applicant.to_feature_dict()
        facts["ml_predicted_class"] = ml_prediction.predicted_class
        facts["pd_default"] = ml_prediction.pd_default
        facts["prob_repay"] = ml_prediction.prob_repay

        final_risk, recommendation, triggered_rules = self.rule_engine.evaluate(facts)

        result = DecisionResult(
            ml_prediction=ml_prediction,
            final_risk_level=final_risk,
            recommendation=recommendation,
            loan_percent_income=applicant.loan_percent_income,
            triggered_rules=triggered_rules,
        )

        if save:
            result.evaluation_id = self.repository.save_decision(applicant, result)

        return result
