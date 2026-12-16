import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np

from dart_flow.config import ExperimentConfig
from dart_flow.traces import (
    CATEGORIES,
    render_chart_svg,
    render_examples_markdown,
    select_examples,
    trace_dataset,
)


def synthetic_values():
    rng = np.random.default_rng(7)
    base = np.concatenate(
        [np.linspace(10, 50, 400), np.linspace(50, 160, 100), np.linspace(160, 40, 200)]
    )
    return base + rng.normal(0, 2.0, len(base))


def test_trace_dataset_records_every_equation_step():
    cfg = ExperimentConfig()
    traces = trace_dataset("nyc_taxi", synthetic_values(), cfg)
    assert len(traces) == 700
    required = {
        "reference_value",
        "observed_value",
        "reference_decision",
        "sensitivity_eq2",
        "stage_budgets_eq6",
        "fidelity_eq7",
        "deviation_eq4",
        "certificate_pass_eq4",
        "regret_first_eq5",
        "recovery_action_eq8",
        "final_decision",
        "final_decision_changed",
    }
    assert required.issubset(traces[0].keys())
    for trace in traces:
        assert 0.0 <= trace["sensitivity_eq2"] <= 1.0
        assert abs(sum(trace["stage_budgets_eq6"]) - cfg.total_regret_budget) < 1e-5
        assert trace["certificate_pass_eq4"] == (
            trace["deviation_eq4"] <= cfg.epsilon + 1e-9
        )
        assert trace["decision_preserved_final"] == (
            not trace["final_decision_changed"]
        )
        if not trace["certificate_pass_eq4"]:
            assert trace["recovery_config_eq8"]


def test_trace_generation_is_deterministic():
    cfg = ExperimentConfig()
    first = trace_dataset("nab", synthetic_values(), cfg)
    second = trace_dataset("nab", synthetic_values(), cfg)
    assert first == second
    assert select_examples(first) == select_examples(second)


def test_select_examples_distinct_and_categorized():
    cfg = ExperimentConfig()
    traces = trace_dataset("uci_electricity", synthetic_values(), cfg)
    examples = select_examples(traces)
    assert examples
    indices = [e["record_index"] for e in examples]
    assert len(indices) == len(set(indices))
    assert all(e["category"] in CATEGORIES for e in examples)
    assert all(e["example_id"].startswith("uci_electricity-") for e in examples)
    for example in examples:
        if example["category"] == "high_sensitivity":
            assert example["sensitivity_eq2"] >= 0.80
        if example["category"] == "certificate_failure_recovery":
            assert not example["certificate_pass_eq4"]
        if example["category"] == "final_decision_changed":
            assert example["final_decision_changed"]


def test_examples_markdown_and_chart_render_without_em_dash():
    cfg = ExperimentConfig()
    examples = select_examples(trace_dataset("nab", synthetic_values(), cfg))
    counts = {
        "nab": {
            "records": 700,
            "certificate_failures": 1,
            "first_pass_flips": 1,
            "final_changed": 1,
            "examples": len(examples),
        },
        "uci_electricity": {
            "records": 700,
            "certificate_failures": 0,
            "first_pass_flips": 0,
            "final_changed": 0,
            "examples": 0,
        },
        "nyc_taxi": {
            "records": 700,
            "certificate_failures": 0,
            "first_pass_flips": 0,
            "final_changed": 0,
            "examples": 0,
        },
    }
    markdown = render_examples_markdown(
        {"nab": examples, "uci_electricity": [], "nyc_taxi": []}, counts, cfg
    )
    assert "Eq. (2)" in markdown and "Eq. (8)" in markdown
    assert "Yahoo Webscope S5" in markdown
    assert "\u2014" not in markdown
    svg = render_chart_svg("nab", examples, cfg.epsilon)
    assert svg.startswith("<svg") and "epsilon" in svg
    assert "\u2014" not in svg
