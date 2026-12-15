"""Core matrix composition and context resolution engine."""

import hashlib
from typing import Any, Dict, List, Optional, Tuple
from varimodus.rules import Rule
from varimodus.types import Context, FlagDefinition, ResolutionResult, ResolutionTrace


class ConfigLayer:
    """Represents a single layer in the configuration hierarchy."""

    def __init__(
        self,
        name: str,
        values: Dict[str, Any],
        rules: Optional[List[Tuple[Rule, Dict[str, Any]]]] = None,
    ) -> None:
        self.name = name
        self.values = values
        self.rules = rules or []


class ConfigMatrix:
    """Cascading configuration matrix and feature flag manager."""

    def __init__(self) -> None:
        self._layers: List[ConfigLayer] = []
        self._flags: Dict[str, FlagDefinition] = {}

    def add_layer(
        self,
        name: str,
        values: Dict[str, Any],
        rules: Optional[List[Tuple[Rule, Dict[str, Any]]]] = None,
    ) -> "ConfigMatrix":
        self._layers.append(ConfigLayer(name=name, values=dict(values), rules=rules or []))
        return self

    def register_flag(self, flag: FlagDefinition) -> "ConfigMatrix":
        self._flags[flag.name] = flag
        return self

    def get(self, key: str, context: Optional[Context] = None, default: Any = None) -> Any:
        res = self.resolve(key, context=context, default=default)
        return res.value

    def resolve(self, key: str, context: Optional[Context] = None, default: Any = None) -> ResolutionResult:
        ctx = context or {}
        for layer in reversed(self._layers):
            for rule, override_dict in layer.rules:
                if key in override_dict and rule.evaluate(ctx):
                    trace = ResolutionTrace(
                        key=key,
                        resolved_value=override_dict[key],
                        source_layer=layer.name,
                        matched_rule=rule.name,
                        reason=f"Matched rule '{rule.name}' in layer '{layer.name}'",
                    )
                    return ResolutionResult(value=override_dict[key], trace=trace)

            if key in layer.values:
                trace = ResolutionTrace(
                    key=key,
                    resolved_value=layer.values[key],
                    source_layer=layer.name,
                    matched_rule=None,
                    reason=f"Resolved static key from layer '{layer.name}'",
                )
                return ResolutionResult(value=layer.values[key], trace=trace)

        trace = ResolutionTrace(
            key=key,
            resolved_value=default,
            source_layer="default",
            matched_rule=None,
            reason="Fallback to default parameter",
        )
        return ResolutionResult(value=default, trace=trace)

    def is_flag_enabled(self, name: str, entity_id: str, context: Optional[Context] = None) -> bool:
        flag_res = self.resolve_flag(name, entity_id, context=context)
        return flag_res.value

    def resolve_flag(self, name: str, entity_id: str, context: Optional[Context] = None) -> ResolutionResult:
        ctx = context or {}
        override_key = f"flag:{name}"
        res = self.resolve(override_key, context=ctx, default=None)

        if res.value is not None:
            trace = ResolutionTrace(
                key=name,
                resolved_value=bool(res.value),
                source_layer=res.trace.source_layer,
                matched_rule=res.trace.matched_rule,
                reason=f"Flag override from matrix layer '{res.trace.source_layer}'",
            )
            return ResolutionResult(value=bool(res.value), trace=trace)

        flag_def = self._flags.get(name)
        if not flag_def:
            trace = ResolutionTrace(
                key=name,
                resolved_value=False,
                source_layer="unregistered",
                reason="Flag not registered in matrix",
            )
            return ResolutionResult(value=False, trace=trace)

        if not flag_def.default_enabled:
            trace = ResolutionTrace(
                key=name,
                resolved_value=False,
                source_layer="definition",
                reason="Flag default state is disabled",
            )
            return ResolutionResult(value=False, trace=trace)

        if flag_def.rollout_percentage >= 100.0:
            trace = ResolutionTrace(
                key=name,
                resolved_value=True,
                source_layer="definition",
                reason="100% rollout enabled",
            )
            return ResolutionResult(value=True, trace=trace)

        if flag_def.rollout_percentage <= 0.0:
            trace = ResolutionTrace(
                key=name,
                resolved_value=False,
                source_layer="definition",
                reason="0% rollout disabled",
            )
            return ResolutionResult(value=False, trace=trace)

        bucket = self._calculate_bucket(name, entity_id, flag_def.salt)
        is_enabled = bucket < flag_def.rollout_percentage

        trace = ResolutionTrace(
            key=name,
            resolved_value=is_enabled,
            source_layer="rollout_bucket",
            reason=f"Entity bucket {bucket:.2f}% vs rollout {flag_def.rollout_percentage}%",
        )
        return ResolutionResult(value=is_enabled, trace=trace)

    @staticmethod
    def _calculate_bucket(flag_name: str, entity_id: str, salt: str) -> float:
        hash_input = f"{salt}:{flag_name}:{entity_id}".encode("utf-8")
        digest = hashlib.sha256(hash_input).hexdigest()
        val = int(digest[:8], 16)
        max_val = 0xFFFFFFFF
        return (val / max_val) * 100.0
