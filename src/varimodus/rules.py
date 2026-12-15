"""Rule matching engine for conditional configuration overrides."""

import fnmatch
from enum import Enum
from typing import Any, Dict, Optional


class MatchOperator(str, Enum):
    EQUALS = "eq"
    NOT_EQUALS = "neq"
    IN = "in"
    NOT_IN = "not_in"
    CONTAINS = "contains"
    GLOB = "glob"
    GREATER_THAN = "gt"
    LESS_THAN = "lt"


class Rule:
    """Defines a matching condition on evaluation context."""

    def __init__(
        self,
        field: str,
        operator: MatchOperator | str,
        value: Any,
        name: Optional[str] = None,
    ) -> None:
        self.field = field
        self.operator = MatchOperator(operator)
        self.value = value
        self.name = name or f"{field}_{self.operator.value}_{value}"

    def evaluate(self, context: Dict[str, Any]) -> bool:
        if self.field not in context:
            return False

        ctx_val = context[self.field]
        op = self.operator

        if op == MatchOperator.EQUALS:
            return ctx_val == self.value
        elif op == MatchOperator.NOT_EQUALS:
            return ctx_val != self.value
        elif op == MatchOperator.IN:
            return ctx_val in self.value
        elif op == MatchOperator.NOT_IN:
            return ctx_val not in self.value
        elif op == MatchOperator.CONTAINS:
            return self.value in ctx_val if hasattr(ctx_val, "__contains__") else False
        elif op == MatchOperator.GLOB:
            return fnmatch.fnmatch(str(ctx_val), str(self.value))
        elif op == MatchOperator.GREATER_THAN:
            return ctx_val > self.value
        elif op == MatchOperator.LESS_THAN:
            return ctx_val < self.value

        return False
