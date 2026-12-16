"""Regret-Budget Allocation Controller.

Plain-language Eq. (5): regret is utility lost versus the reference decision.
Plain-language Eq. (6): split the total regret budget across stages with
inverse sensitivity weights, so sensitive stages get a stricter budget.
Note: this controller is not role-based access control.
"""
from ..types import RecordContext


def utility(ctx: RecordContext, processed_value: float) -> float:
    decision = int(ctx.score(processed_value) >= 1.0)
    if decision == ctx.reference_decision:
        return 1.0
    # A flipped decision loses more utility when the reference was confident.
    return max(0.0, 1.0 - (0.5 + min(0.5, abs(ctx.reference_score - 1.0))))


def regret(ctx: RecordContext, processed_value: float) -> float:
    return max(0.0, 1.0 - utility(ctx, processed_value))


def allocate_budget(total_budget: float, stage_sensitivities: list[float]) -> list[float]:
    weights = [1.0 / max(s, 0.05) for s in stage_sensitivities]
    total = sum(weights)
    return [total_budget * w / total for w in weights]
