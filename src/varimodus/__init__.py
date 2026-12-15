"""Varimodus: Dynamic configuration matrix and feature policy evaluation engine."""

from varimodus.engine import ConfigMatrix
from varimodus.rules import MatchOperator, Rule
from varimodus.types import Context, FlagDefinition, ResolutionResult, ResolutionTrace

__version__ = "0.1.0"
__all__ = [
    "ConfigMatrix",
    "ResolutionResult",
    "ResolutionTrace",
    "Rule",
    "MatchOperator",
    "Context",
    "FlagDefinition",
]
