"""CRVE: Counterfactual Recovery and Validation Engine.

Plain-language Eq. (8) form used here: when certification fails, try
alternative configurations that minimize regret plus cost. If none passes,
retain reference data at full fidelity.
"""
from ..types import CONFIGS, ProcessingConfig, RecordContext, apply_config
from .dice import certify
from .regret_budget import regret


def recover(
    ctx: RecordContext, failed: ProcessingConfig, epsilon: float
) -> tuple[ProcessingConfig, float, bool]:
    candidates = [c for c in CONFIGS if c.cost > failed.cost]
    candidates.sort(key=lambda c: regret(ctx, apply_config(ctx, c.name)) + 0.1 * c.cost)
    for config in candidates:
        value = apply_config(ctx, config.name)
        passed, _ = certify(ctx, value, epsilon)
        if passed:
            return config, value, True
    full = CONFIGS[-1]
    # Final fallback per prep notes: retain reference data. This assumes a
    # reference snapshot is retained for certification and recovery, and
    # its full cost is counted by the caller.
    value = ctx.reference_value if ctx.reference_value is not None else apply_config(ctx, full.name)
    passed, _ = certify(ctx, value, epsilon)
    return full, value, passed
