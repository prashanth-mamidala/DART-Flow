"""Pipeline methods: DART-Flow and the four paper baselines.

Plain-language Eq. (9): overall objective minimizes weighted cost plus
latency plus regret. Plain-language Eq. (10): parameters update from
validation feedback. Here the feedback update is a simple epsilon tightening
after repeated certification failures, recorded in the run log counters.
"""
import time

import numpy as np

from .components import afpe, crve, dice, dsme
from .components.regret_budget import allocate_budget, regret
from .config import ExperimentConfig
from .types import CONFIGS, RecordContext, apply_config

METHODS = [
    "conventional_etl",
    "rule_based",
    "standard_stream",
    "ai_adaptive",
    "dart_flow",
]

CONFIG_BY_NAME = {c.name: c for c in CONFIGS}
COMPONENT_OVERHEAD = {"dart_flow": 0.08, "ai_adaptive": 0.04}


def build_contexts(values: np.ndarray, cfg: ExperimentConfig) -> list[RecordContext]:
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    median = float(np.median(values))
    q01, q90, q95, q99 = [float(np.quantile(values, q)) for q in (0.01, cfg.decision_quantile, 0.95, 0.99)]
    q25, q75 = [float(np.quantile(values, q)) for q in (0.25, 0.75)]
    iqr = max(q75 - q25, 1e-9)
    # Deterministic corruption injection, matching the prep notes setup
    # description: missing values, noise, and delay. Reference decisions use
    # clean values. Pipeline methods see corrupted observed values.
    rng = np.random.default_rng(cfg.seed)
    contexts = []
    for i, value in enumerate(values):
        start = max(0, i - cfg.rolling_window + 1)
        rolling = float(np.mean(values[start : i + 1]))
        observed = float(value + rng.normal(0.0, 0.12 * iqr))
        roll = rng.random()
        if roll < 0.05:
            observed = rolling  # missing value imputed with rolling mean
        elif roll < 0.08 and i > 0:
            observed = float(values[i - 1])  # delayed record
        contexts.append(
            RecordContext(
                observed, rolling, median, q01, q90, q95, q99, iqr,
                reference_value=float(value),
            )
        )
    return contexts


def run_method(values: np.ndarray, method: str, cfg: ExperimentConfig) -> dict:
    contexts = build_contexts(values, cfg)
    start = time.perf_counter()
    correct = invariant = failures = recovered = 0
    regret_sum = cost_sum = 0.0
    epsilon = cfg.epsilon
    consecutive_failures = 0

    for ctx in contexts:
        sens = dsme.sensitivity(ctx)
        stage_budgets = allocate_budget(cfg.total_regret_budget, [sens, sens * 0.8, sens * 0.6])
        regret_limit = stage_budgets[0]

        if method == "conventional_etl":
            config = CONFIG_BY_NAME["cleaned"]
            processed = apply_config(ctx, config.name)
            cost = config.cost
        elif method == "rule_based":
            config = CONFIG_BY_NAME["cleaned" if ctx.value > ctx.q95 else "quantized"]
            processed = apply_config(ctx, config.name)
            cost = config.cost
        elif method == "standard_stream":
            config = CONFIG_BY_NAME["smoothed"]
            processed = apply_config(ctx, config.name)
            cost = config.cost
        elif method == "ai_adaptive":
            config = CONFIG_BY_NAME["full" if sens > 0.65 else "smoothed" if sens > 0.35 else "aggressive"]
            processed = apply_config(ctx, config.name)
            cost = config.cost + COMPONENT_OVERHEAD[method]
        elif method == "dart_flow":
            config = afpe.choose_config(ctx, epsilon, regret_limit)
            processed = apply_config(ctx, config.name)
            cost = config.cost + COMPONENT_OVERHEAD[method]
            passed, _ = dice.certify(ctx, processed, cfg.epsilon)
            if not passed:
                failures += 1
                consecutive_failures += 1
                config, processed, ok = crve.recover(ctx, config, cfg.epsilon)
                cost += config.cost
                if ok:
                    recovered += 1
                # Eq. (10) style feedback: tighten after repeated failures.
                if consecutive_failures >= 20:
                    epsilon = max(0.05, epsilon * 0.95)
                    consecutive_failures = 0
            else:
                consecutive_failures = 0
        else:
            raise ValueError(method)

        decision = int(ctx.score(processed) >= 1.0)
        correct += int(decision == ctx.reference_decision)
        passed, _ = dice.certify(ctx, processed, cfg.epsilon)
        invariant += int(passed)
        regret_sum += regret(ctx, processed)
        cost_sum += cost

    elapsed = time.perf_counter() - start
    n = max(len(contexts), 1)
    return {
        "method": method,
        "records": len(contexts),
        "decision_accuracy_pct": round(100.0 * correct / n, 2),
        "invariance_rate_pct": round(100.0 * invariant / n, 2),
        "mean_regret": round(regret_sum / n, 4),
        "latency_ms_per_record": round(1000.0 * elapsed / n, 4),
        "throughput_records_per_sec": round(n / elapsed, 1) if elapsed > 0 else None,
        "mean_cost_units": round(cost_sum / n, 4),
        "certification_failures": failures,
        "recovery_rate_pct": round(100.0 * recovered / failures, 2) if failures else None,
    }
