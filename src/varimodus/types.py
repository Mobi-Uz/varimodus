"""Type definitions and data structures for Varimodus."""

from dataclasses import dataclass
from typing import Any, Dict, Optional

Context = Dict[str, Any]


@dataclass(frozen=True)
class FlagDefinition:
    """Definition of a feature flag with default state and percentage rollout parameters."""

    name: str
    default_enabled: bool = False
    rollout_percentage: float = 100.0  # 0.0 to 100.0
    salt: str = "default_salt"


@dataclass
class ResolutionTrace:
    """Detailed trace log for auditing how a value or flag state was resolved."""

    key: str
    resolved_value: Any
    source_layer: str
    matched_rule: Optional[str] = None
    reason: str = ""


@dataclass
class ResolutionResult:
    """Wrapper holding a resolved configuration value or feature flag evaluation along with audit details."""

    value: Any
    trace: ResolutionTrace
