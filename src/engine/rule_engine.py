import json
import operator
from pathlib import Path
from typing import Any, Dict, List, Tuple

from src.config import RULES_PATH
from src.schemas import TriggeredRule

OPERATORS = {
    ">": operator.gt,
    ">=": operator.ge,
    "<": operator.lt,
    "<=": operator.le,
    "==": operator.eq,
    "!=": operator.ne,
}

DEFAULT_RECOMMENDATIONS = {
    "Good": "Rekomendacja pozytywna",
    "Standard": "Wymagana ręczna weryfikacja analityka",
    "Bad": "Rekomendacja negatywna (wysokie ryzyko niespłacenia)",
}


class ForwardChainingRuleEngine:

    def __init__(self, rules_path: Path = RULES_PATH):
        self.rules_path = Path(rules_path)
        self.rules: List[Dict[str, Any]] = self._load_rules()

    def _load_rules(self) -> List[Dict[str, Any]]:
        if not self.rules_path.exists():
            raise FileNotFoundError(f"Nie znaleziono bazy reguł: {self.rules_path}")
        with open(self.rules_path, "r", encoding="utf-8") as f:
            rules = json.load(f)
        return sorted(rules, key=lambda r: r.get("priority", 0), reverse=True)

    def _evaluate_condition(self, facts: Dict[str, Any], condition: Dict[str, Any]) -> bool:
        field = condition["field"]
        op_symbol = condition["op"]
        threshold = condition["value"]

        if field not in facts or op_symbol not in OPERATORS:
            return False
        return OPERATORS[op_symbol](facts[field], threshold)

    def evaluate(self, facts: Dict[str, Any]) -> Tuple[str, str, List[TriggeredRule]]:
        triggered: List[TriggeredRule] = []

        for rule in self.rules:
            conditions = rule.get("conditions", [])
            if all(self._evaluate_condition(facts, cond) for cond in conditions):
                action = rule.get("action", {})
                triggered.append(
                    TriggeredRule(
                        rule_id=rule["id"],
                        rule_name=rule["name"],
                        priority=rule.get("priority", 0),
                        reason=rule["reason"],
                        override_risk=action.get("override_risk"),
                        recommendation=action.get("recommendation"),
                    )
                )

        ml_class = facts["ml_predicted_class"]
        final_risk = ml_class
        recommendation = DEFAULT_RECOMMENDATIONS.get(ml_class, "Wymagana weryfikacja")

        if triggered:
            top_rule = triggered[0]
            if top_rule.override_risk:
                final_risk = top_rule.override_risk
            if top_rule.recommendation:
                recommendation = top_rule.recommendation

        return final_risk, recommendation, triggered
