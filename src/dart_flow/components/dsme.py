"""DSME: Decision Sensitivity Mapping Engine.

Plain-language Eq. (2) form used here: sensitivity is a perturbation ratio,
the change in decision score divided by the size of the input perturbation,
combined with closeness to the decision threshold.
"""
from ..types import RecordContext


def sensitivity(ctx: RecordContext) -> float:
    delta = max(0.01 * ctx.iqr, 1e-9)
    ratio = abs(ctx.score(ctx.value + delta) - ctx.score(ctx.value - delta)) / (2 * delta)
    # Normalize ratio by a typical score slope and weight threshold closeness.
    closeness = 1.0 / (1.0 + 5.0 * abs(ctx.reference_score - 1.0))
    return float(min(1.0, 0.5 * closeness + 0.5 * closeness * min(1.0, ratio * ctx.iqr)))
