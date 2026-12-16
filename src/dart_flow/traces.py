"""Per-record DART-Flow decision traces and worked examples.

This module replays the exact DART-Flow branch from pipeline.py over each
runnable dataset, records every equation step per record, then selects a
deterministic, balanced set of worked examples:

- normal_pass: certificate passes on the first pass, decision preserved
- high_sensitivity: Eq. (2) sensitivity at or above 0.80
- certificate_failure_recovery: Eq. (4) fails, CRVE Eq. (8) recovery runs
- first_pass_decision_flip: first processed decision differs from reference
- final_decision_changed: final decision differs from reference even though
  the final deviation is within epsilon (a near-threshold crossing)

Outputs: docs/examples.md, docs/assets/trace-<dataset>.svg charts, and
results/traces/<dataset>.csv plus results/traces/traces.json.

These are measured simulation traces. They do not reproduce the paper
headline numbers, which stay separate in the README.
"""
import csv
import json
from pathlib import Path

import numpy as np

from .components import afpe, crve, dice, dsme
from .components.regret_budget import allocate_budget, regret
from .config import ExperimentConfig
from .data.loaders import LOADERS
from .pipeline import COMPONENT_OVERHEAD, build_contexts
from .types import apply_config

ROOT = Path(__file__).resolve().parents[2]
RUNNABLE = ["nab", "uci_electricity", "nyc_taxi"]
DATASET_LABELS = {
    "nab": "NAB",
    "uci_electricity": "UCI Electricity subset",
    "nyc_taxi": "NYC Taxi hourly counts",
    "yahoo_webscope_s5": "Yahoo Webscope S5",
}
VALUE_UNITS = {
    "nab": "normalized units (each series normalized by its own median and IQR before pooling)",
    "uci_electricity": "normalized units (each client normalized by its own median and IQR before pooling)",
    "nyc_taxi": "hourly pickup counts",
}
DECISION_LABELS = {
    "nab": ("no alert", "alert"),
    "uci_electricity": ("normal demand", "high demand alert"),
    "nyc_taxi": ("normal hour", "high demand hour alert"),
}
CATEGORIES = [
    "normal_pass",
    "high_sensitivity",
    "certificate_failure_recovery",
    "first_pass_decision_flip",
    "final_decision_changed",
]
EXAMPLES_PER_CATEGORY = 3


def _decision_label(dataset: str, decision: int) -> str:
    labels = DECISION_LABELS.get(dataset, ("decision 0", "decision 1"))
    return labels[decision]


def trace_dataset(dataset: str, values: np.ndarray, cfg: ExperimentConfig) -> list[dict]:
    """Replay the DART-Flow branch record by record, capturing each step.

    Mirrors pipeline.run_method for method="dart_flow", including the
    Eq. (10) style epsilon tightening after 20 consecutive failures, so the
    trace state matches the aggregate experiment run.
    """
    contexts = build_contexts(values, cfg)
    epsilon_afpe = cfg.epsilon
    consecutive_failures = 0
    traces = []

    for index, ctx in enumerate(contexts):
        sensitivity = dsme.sensitivity(ctx)  # Eq. (2)
        stage_budgets = allocate_budget(  # Eq. (6)
            cfg.total_regret_budget, [sensitivity, sensitivity * 0.8, sensitivity * 0.6]
        )
        regret_limit = stage_budgets[0]
        config = afpe.choose_config(ctx, epsilon_afpe, regret_limit)  # Eq. (7)
        processed = apply_config(ctx, config.name)
        cost = config.cost + COMPONENT_OVERHEAD["dart_flow"]
        passed, deviation = dice.certify(ctx, processed, cfg.epsilon)  # Eq. (4)
        first_decision = int(ctx.score(processed) >= 1.0)
        first_regret = regret(ctx, processed)  # Eq. (5)

        recovery_action = "none, certificate passed"
        recovery_config = ""
        final_value = processed
        if not passed:
            consecutive_failures += 1
            recovered_config, final_value, ok = crve.recover(ctx, config, cfg.epsilon)  # Eq. (8)
            recovery_config = recovered_config.name
            cost += recovered_config.cost
            if (
                ctx.reference_value is not None
                and abs(final_value - ctx.reference_value) < 1e-12
            ):
                recovery_action = (
                    "CRVE tried higher-cost configurations, none certified, "
                    "retained reference value at full fidelity"
                )
            else:
                recovery_action = (
                    f"CRVE reprocessed with {recovered_config.name} configuration, "
                    f"certificate {'passed' if ok else 'still failed'}"
                )
            if consecutive_failures >= 20:  # Eq. (10) feedback
                epsilon_afpe = max(0.05, epsilon_afpe * 0.95)
                consecutive_failures = 0
        else:
            consecutive_failures = 0

        final_passed, final_deviation = dice.certify(ctx, final_value, cfg.epsilon)
        final_decision = int(ctx.score(final_value) >= 1.0)
        traces.append(
            {
                "dataset": dataset,
                "record_index": index,
                "reference_value": round(float(ctx.reference_value), 6),
                "observed_value": round(float(ctx.value), 6),
                "rolling_mean": round(float(ctx.rolling_mean), 6),
                "reference_score": round(float(ctx.reference_score), 6),
                "observed_score": round(float(ctx.score(ctx.value)), 6),
                "reference_decision": ctx.reference_decision,
                "reference_decision_label": _decision_label(dataset, ctx.reference_decision),
                "sensitivity_eq2": round(float(sensitivity), 6),
                "stage_budgets_eq6": [round(float(b), 6) for b in stage_budgets],
                "regret_limit_eq6": round(float(regret_limit), 6),
                "epsilon_afpe": round(float(epsilon_afpe), 6),
                "epsilon_dice_eq4": cfg.epsilon,
                "fidelity_eq7": config.name,
                "predicted_deviation_eq7": round(
                    float(afpe.predicted_deviation(ctx, config.name)), 6
                ),
                "first_processed_value": round(float(processed), 6),
                "first_processed_score": round(float(ctx.score(processed)), 6),
                "first_decision": first_decision,
                "first_decision_label": _decision_label(dataset, first_decision),
                "deviation_eq4": round(float(deviation), 6),
                "certificate_pass_eq4": bool(passed),
                "regret_first_eq5": round(float(first_regret), 6),
                "recovery_action_eq8": recovery_action,
                "recovery_config_eq8": recovery_config,
                "final_processed_value": round(float(final_value), 6),
                "final_processed_score": round(float(ctx.score(final_value)), 6),
                "final_decision": final_decision,
                "final_decision_label": _decision_label(dataset, final_decision),
                "final_deviation_eq4": round(float(final_deviation), 6),
                "final_certificate_pass_eq4": bool(final_passed),
                "regret_final_eq5": round(float(regret(ctx, final_value)), 6),
                "first_decision_changed": bool(first_decision != ctx.reference_decision),
                "final_decision_changed": bool(final_decision != ctx.reference_decision),
                "decision_preserved_final": bool(final_decision == ctx.reference_decision),
                "cost_units_total": round(float(cost), 4),
            }
        )
    return traces


def _eligible(trace: dict, category: str) -> bool:
    if category == "normal_pass":
        return (
            trace["certificate_pass_eq4"]
            and not trace["first_decision_changed"]
            and trace["sensitivity_eq2"] < 0.50
        )
    if category == "high_sensitivity":
        return trace["sensitivity_eq2"] >= 0.80
    if category == "certificate_failure_recovery":
        return not trace["certificate_pass_eq4"]
    if category == "first_pass_decision_flip":
        return trace["first_decision_changed"]
    if category == "final_decision_changed":
        return trace["final_decision_changed"]
    raise ValueError(category)


def select_examples(
    traces: list[dict], per_category: int = EXAMPLES_PER_CATEGORY
) -> list[dict]:
    """Deterministically pick spread-out, distinct examples per category."""
    selected: list[dict] = []
    used: set[int] = set()
    for category in CATEGORIES:
        pool = [t for t in traces if _eligible(t, category) and t["record_index"] not in used]
        if not pool:
            continue
        picks = []
        if len(pool) <= per_category:
            picks = pool
        else:
            positions = np.linspace(0, len(pool) - 1, per_category).round().astype(int)
            seen_positions = set()
            for pos in positions:
                while pos in seen_positions and pos < len(pool) - 1:
                    pos += 1
                seen_positions.add(int(pos))
                picks.append(pool[int(pos)])
        for trace in picks:
            used.add(trace["record_index"])
            selected.append({"category": category, **trace})
    for number, trace in enumerate(selected, start=1):
        trace["example_id"] = f"{trace['dataset']}-{number:02d}"
    return selected


def _fmt(value: float, digits: int = 4) -> str:
    return f"{value:.{digits}f}"


def render_chart_svg(dataset: str, examples: list[dict], epsilon: float) -> str:
    """Simple dependency-free SVG: first-pass deviation vs epsilon per example."""
    width, height = 860, 340
    left, right, top, bottom = 56, 16, 36, 64
    plot_w = width - left - right
    plot_h = height - top - bottom
    max_dev = max([epsilon * 1.4] + [e["deviation_eq4"] for e in examples])
    bar_w = plot_w / max(len(examples), 1)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img">',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        f'<text x="{left}" y="22" font-family="sans-serif" font-size="15" '
        f'fill="#111827">{DATASET_LABELS[dataset]}: first-pass deviation E_D,t per worked example</text>',
    ]
    eps_y = top + plot_h - (epsilon / max_dev) * plot_h
    for i, example in enumerate(examples):
        dev = example["deviation_eq4"]
        bar_h = (dev / max_dev) * plot_h
        x = left + i * bar_w + 3
        y = top + plot_h - bar_h
        if example["final_decision_changed"]:
            color = "#b91c1c"
        elif not example["certificate_pass_eq4"]:
            color = "#d97706"
        else:
            color = "#15803d"
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w - 6:.1f}" height="{bar_h:.1f}" fill="{color}">'
            f"<title>{example['example_id']} record {example['record_index']} "
            f"deviation {_fmt(dev)} category {example['category']}</title></rect>"
        )
        parts.append(
            f'<text x="{x + (bar_w - 6) / 2:.1f}" y="{top + plot_h + 14}" font-family="sans-serif" '
            f'font-size="9" fill="#374151" text-anchor="middle">{i + 1}</text>'
        )
    parts.append(
        f'<line x1="{left}" y1="{eps_y:.1f}" x2="{width - right}" y2="{eps_y:.1f}" '
        f'stroke="#111827" stroke-dasharray="5 4"/>'
    )
    parts.append(
        f'<text x="{width - right}" y="{eps_y - 6:.1f}" font-family="sans-serif" font-size="11" '
        f'fill="#111827" text-anchor="end">epsilon = {_fmt(epsilon, 2)} (Eq. 4 certificate limit)</text>'
    )
    parts.append(
        f'<line x1="{left}" y1="{top + plot_h}" x2="{width - right}" y2="{top + plot_h}" stroke="#9ca3af"/>'
    )
    legend_y = height - 18
    for x, color, label in [
        (left, "#15803d", "certificate passed"),
        (left + 190, "#d97706", "certificate failed, CRVE recovery"),
        (left + 470, "#b91c1c", "final decision changed"),
    ]:
        parts.append(f'<rect x="{x}" y="{legend_y - 10}" width="12" height="12" fill="{color}"/>')
        parts.append(
            f'<text x="{x + 17}" y="{legend_y}" font-family="sans-serif" font-size="11" '
            f'fill="#374151">{label}</text>'
        )
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def _example_markdown(example: dict) -> list[str]:
    budgets = ", ".join(_fmt(b, 6) for b in example["stage_budgets_eq6"])
    cert = "PASS" if example["certificate_pass_eq4"] else "FAIL"
    final_outcome = (
        "CHANGED versus reference"
        if example["final_decision_changed"]
        else "PRESERVED versus reference"
    )
    return [
        f"#### {example['example_id']} record {example['record_index']} ({example['category']})",
        "",
        f"1. Reference: value {_fmt(example['reference_value'])}, score "
        f"{_fmt(example['reference_score'])}, decision "
        f"\"{example['reference_decision_label']}\" (threshold score 1.0). "
        f"Observed pipeline input after injected noise, missing, or delay: "
        f"value {_fmt(example['observed_value'])}, score {_fmt(example['observed_score'])}.",
        f"2. Eq. (2) DSME sensitivity: {_fmt(example['sensitivity_eq2'])}. "
        + (
            "High sensitivity, a small value change can move this decision."
            if example["sensitivity_eq2"] >= 0.80
            else "Lower sensitivity, this decision is comparatively robust."
        ),
        f"3. Eq. (6) regret budget split across three stages: [{budgets}], "
        f"stage 1 regret limit {_fmt(example['regret_limit_eq6'], 6)} of total budget 0.02.",
        f"4. Eq. (7) AFPE fidelity chosen: {example['fidelity_eq7']}, "
        f"predicted deviation {_fmt(example['predicted_deviation_eq7'])}.",
        f"5. First processed: value {_fmt(example['first_processed_value'])}, score "
        f"{_fmt(example['first_processed_score'])}, decision "
        f"\"{example['first_decision_label']}\".",
        f"6. Eq. (4) DICE: deviation E_D,t {_fmt(example['deviation_eq4'])} versus "
        f"epsilon {_fmt(example['epsilon_dice_eq4'], 2)}, certificate {cert}. "
        f"Eq. (5) first-pass regret {_fmt(example['regret_first_eq5'])}.",
        f"7. Eq. (8) CRVE: {example['recovery_action_eq8']}.",
        f"8. Final: value {_fmt(example['final_processed_value'])}, score "
        f"{_fmt(example['final_processed_score'])}, decision "
        f"\"{example['final_decision_label']}\", final deviation "
        f"{_fmt(example['final_deviation_eq4'])}, final regret "
        f"{_fmt(example['regret_final_eq5'])}, cost units {_fmt(example['cost_units_total'], 2)}. "
        f"Decision {final_outcome}.",
        "",
    ]


def render_examples_markdown(
    examples_by_dataset: dict[str, list[dict]],
    counts_by_dataset: dict[str, dict],
    cfg: ExperimentConfig,
) -> str:
    lines = [
        "# DART-Flow worked examples: where every decision changes",
        "",
        "Generated deterministically by `python -m dart_flow.traces`. Do not edit",
        "numbers by hand. Regenerate instead, so this document always matches the",
        "machine-readable traces in `results/traces/`.",
        "",
        "Each example replays one record through the pipeline code in order:",
        "reference decision, Eq. (2) sensitivity, Eq. (6) regret budget, Eq. (7)",
        "fidelity choice, Eq. (4) certificate, Eq. (5) regret, Eq. (8) recovery,",
        "and the final decision. Decision score threshold is 1.0 at the 90th",
        f"percentile. Simulation epsilon is {_fmt(cfg.epsilon, 2)} and total regret",
        f"budget is {_fmt(cfg.total_regret_budget, 2)}. These are transparent",
        "simulation choices, not claimed paper parameters.",
        "",
        "Honest reading notes:",
        "",
        "- AFPE prediction in this simulation is conservative, so Eq. (7) chooses",
        "  full fidelity on the traced records. When Eq. (4) still fails because",
        "  the observed input was corrupted, CRVE has no higher-cost configuration",
        "  left and falls back to the retained reference value. That is why",
        "  recovery restores the reference decision in failure examples, and why",
        "  measured cost overhead is high. Read the cost units with each example.",
        "- A certificate pass does not guarantee the same decision. Near the",
        "  threshold, a deviation within epsilon can still cross score 1.0. The",
        "  final_decision_changed examples show that physically.",
        "- Regret in this simulation is 0 when the decision label matches, even",
        "  if the score moved within tolerance. A flipped label carries regret.",
        "- Eq. (6) budget split is constant across traced records in this",
        "  simulation, because stage sensitivities are fixed ratios of the",
        "  record sensitivity (1.0, 0.8, 0.6) and inverse weights normalize",
        "  out. The inverse-sensitivity rule is in code, but per-record budget",
        "  adaptation is not yet demonstrated. Do not claim it live.",
        "- Yahoo Webscope S5 is not traced. Access requires a signed Yahoo Data",
        "  Sharing Agreement and the mirror requires login and accepting",
        "  conditions. No unauthorized mirror was used.",
        "- These measured simulation traces do not reproduce the paper headline",
        "  numbers. Paper numbers stay separate in the README.",
        "",
    ]
    for dataset in RUNNABLE:
        examples = examples_by_dataset[dataset]
        counts = counts_by_dataset[dataset]
        lines += [
            f"## {DATASET_LABELS[dataset]}",
            "",
            f"Values are in {VALUE_UNITS[dataset]}. Decision task: "
            f"\"{DECISION_LABELS[dataset][1]}\" when the reference score reaches 1.0.",
            f"Full replay: {counts['records']} records, "
            f"{counts['certificate_failures']} certificate failures, "
            f"{counts['first_pass_flips']} first-pass decision flips, "
            f"{counts['final_changed']} final decisions changed. "
            f"Worked examples below: {len(examples)}.",
            "",
            f"![{DATASET_LABELS[dataset]} trace chart](assets/trace-{dataset}.svg)",
            "",
            "| # | Example | Record | Category | Ref score | Sensitivity Eq. (2) | Fidelity Eq. (7) | Deviation Eq. (4) | Cert | Regret Eq. (5) first to final | Recovery Eq. (8) | Final decision |",
            "| ---: | --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- | --- | --- |",
        ]
        for i, e in enumerate(examples, start=1):
            recovery = e["recovery_config_eq8"] or "none"
            final = "CHANGED" if e["final_decision_changed"] else "preserved"
            lines.append(
                f"| {i} | {e['example_id']} | {e['record_index']} | {e['category']} | "
                f"{_fmt(e['reference_score'])} | {_fmt(e['sensitivity_eq2'])} | "
                f"{e['fidelity_eq7']} | {_fmt(e['deviation_eq4'])} | "
                f"{'PASS' if e['certificate_pass_eq4'] else 'FAIL'} | "
                f"{_fmt(e['regret_first_eq5'])} to {_fmt(e['regret_final_eq5'])} | "
                f"{recovery} | {final} |"
            )
        lines += ["", "### Step by step", ""]
        for example in examples:
            lines += _example_markdown(example)
    lines += [
        "## Yahoo Webscope S5",
        "",
        "Not run and not traced, for the access reason stated above. No example",
        "numbers are reported for Yahoo S5.",
        "",
    ]
    return "\n".join(lines)


def _flatten(example: dict) -> dict:
    flat = {}
    for key, value in example.items():
        if key == "stage_budgets_eq6":
            for i, budget in enumerate(value, start=1):
                flat[f"stage_budget_{i}_eq6"] = budget
        else:
            flat[key] = value
    return flat


def generate(root: Path = ROOT, cfg: ExperimentConfig | None = None) -> dict:
    cfg = cfg or ExperimentConfig()
    examples_by_dataset: dict[str, list[dict]] = {}
    counts_by_dataset: dict[str, dict] = {}
    all_examples: list[dict] = []

    traces_dir = root / "results" / "traces"
    assets_dir = root / "docs" / "assets"
    traces_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    for dataset in RUNNABLE:
        values, _meta = LOADERS[dataset](cfg.max_records_per_dataset)
        traces = trace_dataset(dataset, values, cfg)
        examples = select_examples(traces)
        examples_by_dataset[dataset] = examples
        counts_by_dataset[dataset] = {
            "records": len(traces),
            "certificate_failures": sum(not t["certificate_pass_eq4"] for t in traces),
            "first_pass_flips": sum(t["first_decision_changed"] for t in traces),
            "final_changed": sum(t["final_decision_changed"] for t in traces),
            "examples": len(examples),
        }
        all_examples.extend(examples)
        flat = [_flatten(e) for e in examples]
        with (traces_dir / f"{dataset}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(flat[0].keys()))
            writer.writeheader()
            writer.writerows(flat)
        (assets_dir / f"trace-{dataset}.svg").write_text(
            render_chart_svg(dataset, examples, cfg.epsilon)
        )
        print(
            f"{dataset}: {len(traces)} records replayed, {len(examples)} examples, "
            f"{counts_by_dataset[dataset]['certificate_failures']} certificate failures"
        )

    payload = {
        "config": cfg.__dict__,
        "note": (
            "Measured simulation traces, deterministic seed from config. "
            "Yahoo Webscope S5 not run due to gated access. Paper headline "
            "numbers are not reproduced by this simulation."
        ),
        "counts": counts_by_dataset,
        "examples": all_examples,
    }
    (traces_dir / "traces.json").write_text(json.dumps(payload, indent=2) + "\n")
    (root / "docs" / "examples.md").write_text(
        render_examples_markdown(examples_by_dataset, counts_by_dataset, cfg)
    )
    print(f"Wrote {root / 'docs' / 'examples.md'}")
    print(f"Wrote {traces_dir / 'traces.json'}")
    return payload


def main() -> None:
    generate()


if __name__ == "__main__":
    main()
