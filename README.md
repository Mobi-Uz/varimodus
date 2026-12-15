# Varimodus

> Dynamic configuration matrix, context-aware variant resolution, and feature policy evaluation engine for Python 3.12.

Varimodus provides a zero-dependency, context-aware cascading configuration engine with deterministic feature flag rollouts and transparent resolution tracing.

## Features

- **Layered Composition**: Combine defaults, environment profiles, and dynamic overlays seamlessly.
- **Rule-Based Matching**: Evaluate context dynamic predicates (`eq`, `neq`, `in`, `contains`, `glob`, `gt`, `lt`).
- **Deterministic Rollouts**: Percentage feature flag rollouts using SHA-256 entity hashing.
- **Audit Traces**: Every lookup provides full transparency into which layer and rule resolved the value.
- **Zero Dependencies**: Pure Python 3.12 standard library implementation.

## Quickstart

```python
from varimodus import ConfigMatrix, FlagDefinition, Rule, MatchOperator

# Initialize matrix
matrix = ConfigMatrix()

# Add base layer
matrix.add_layer("base", {
    "max_retries": 3,
    "timeout": 5.0,
})

# Add layer with context rules
matrix.add_layer("env", values={}, rules=[
    (Rule("env", MatchOperator.EQUALS, "production"), {"timeout": 1.5, "max_retries": 5}),
])

# Resolve value with evaluation context
result = matrix.resolve("timeout", context={"env": "production"})
print(result.value)  # 1.5
print(result.trace.reason)  # Matched rule 'env_eq_production' in layer 'env'

# Feature flag rollouts
matrix.register_flag(FlagDefinition(
    name="beta_ui",
    default_enabled=True,
    rollout_percentage=50.0
))

is_active = matrix.is_flag_enabled("beta_ui", entity_id="usr_98412")
```

## Running Tests

```bash
python -m unittest discover -v
```
