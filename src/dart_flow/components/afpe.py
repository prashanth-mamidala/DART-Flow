"""AFPE: Adaptive Fidelity Processing Engine.

Plain-language Eq. (7) form used here: pick the cheapest processing
configuration predicted to satisfy invariance and regret limits.
The prediction is intentionally imperfect: it uses a nominal deviation
factor per configuration scaled by local volatility. DICE then checks the
actual deviation, and CRVE recovers when the prediction was optimistic.
"""
from ..types import CONFIGS, ProcessingConfig, RecordContext

NOMINAL_DEVIATION = {
    "aggressive": 0.35,
    "quantized": 0.20,
    "smoothed": 0.15,
    "cleaned": 0.05,
    "full": 0.0,
}


def predicted_deviation(ctx: RecordContext, config_name: str) -> float:
    volatility = abs(ctx.score(ctx.value) - ctx.score(ctx.rolling_mean))
    # Base term accounts for input noise uncertainty in this simulation.
    return 0.12 + NOMINAL_DEVIATION[config_name] * (0.5 + volatility)


def choose_config(ctx: RecordContext, epsilon: float, regret_limit: float) -> ProcessingConfig:
    # regret_limit tightens the effective tolerance for sensitive records.
    effective_epsilon = epsilon * (0.5 + min(1.0, regret_limit * 25.0))
    for config in sorted(CONFIGS, key=lambda c: c.cost):
        if predicted_deviation(ctx, config.name) <= effective_epsilon:
            return config
    return CONFIGS[-1]
