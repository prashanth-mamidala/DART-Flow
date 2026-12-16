import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from dart_flow.components import afpe, crve, dice, dsme
from dart_flow.components.regret_budget import allocate_budget, regret
from dart_flow.config import ExperimentConfig
from dart_flow.pipeline import run_method
from dart_flow.types import CONFIGS, RecordContext


def ctx(value=100.0):
    return RecordContext(
        value=value, rolling_mean=50.0, median=50.0, q01=10.0,
        q90=100.0, q95=110.0, q99=130.0, iqr=40.0,
    )


def test_dsme_sensitivity_in_range():
    assert 0.0 <= dsme.sensitivity(ctx()) <= 1.0


def test_dice_certificate_rule():
    passed, deviation = dice.certify(ctx(), 100.0, epsilon=0.10)
    assert passed and deviation == 0.0
    passed, _ = dice.certify(ctx(), 50.0, epsilon=0.10)
    assert not passed


def test_regret_budget_inverse_sensitivity():
    budgets = allocate_budget(0.02, [0.9, 0.1])
    assert budgets[0] < budgets[1]
    assert abs(sum(budgets) - 0.02) < 1e-9


def test_regret_zero_when_decision_preserved():
    assert regret(ctx(), 100.0) == 0.0
    assert regret(ctx(), 50.0) > 0.0


def test_afpe_and_crve_return_configs():
    chosen = afpe.choose_config(ctx(), epsilon=0.10, regret_limit=0.01)
    assert chosen in CONFIGS
    recovered, value, ok = crve.recover(ctx(), CONFIGS[0], epsilon=0.10)
    assert ok and recovered in CONFIGS


def test_pipeline_runs_all_methods_on_synthetic_series():
    values = np.concatenate([np.linspace(10, 50, 200), np.linspace(50, 150, 50)])
    for method in ["conventional_etl", "rule_based", "standard_stream", "ai_adaptive", "dart_flow"]:
        result = run_method(values, method, ExperimentConfig())
        assert result["records"] == 250
        assert 0.0 <= result["decision_accuracy_pct"] <= 100.0
