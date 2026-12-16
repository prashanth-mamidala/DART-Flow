"""DICE: Decision-Invariance Certification Engine.

Plain-language Eq. (4) form used here: certify when the absolute deviation
between processed and reference decision scores, E_D,t, is at or below
epsilon_t.
"""
from ..types import RecordContext


def deviation(ctx: RecordContext, processed_value: float) -> float:
    return abs(ctx.score(processed_value) - ctx.reference_score)


def certify(ctx: RecordContext, processed_value: float, epsilon: float) -> tuple[bool, float]:
    e_d = deviation(ctx, processed_value)
    return e_d <= epsilon, e_d
