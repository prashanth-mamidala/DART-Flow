"""Experiment runner. Writes results/results.json and results/results.csv."""
import csv
import json
from pathlib import Path

from .config import ExperimentConfig
from .data.loaders import LOADERS
from .pipeline import METHODS, run_method

ROOT = Path(__file__).resolve().parents[2]


def main() -> None:
    cfg = ExperimentConfig()
    output = {"config": cfg.__dict__, "datasets": {}}
    rows = []

    for dataset_name, loader in LOADERS.items():
        print(f"Dataset: {dataset_name}")
        try:
            values, meta = loader(cfg.max_records_per_dataset)
        except Exception as exc:  # keep other datasets running, report honestly
            meta = {"status": "not_run", "reason": f"{type(exc).__name__}: {exc}"}
            values = None
        if values is None:
            print(f"  not run: {meta.get('reason')}")
            output["datasets"][dataset_name] = meta
            continue

        print(f"  records: {len(values)}")
        results = []
        standard_cost = None
        for method in METHODS:
            result = run_method(values, method, cfg)
            if method == "standard_stream":
                standard_cost = result["mean_cost_units"]
            results.append(result)
            print(
                f"  {method}: accuracy {result['decision_accuracy_pct']}% "
                f"invariance {result['invariance_rate_pct']}% regret {result['mean_regret']}"
            )
        for result in results:
            result["overhead_vs_standard_stream_pct"] = round(
                100.0 * (result["mean_cost_units"] / standard_cost - 1.0), 2
            )
            rows.append({"dataset": dataset_name, **result})
        output["datasets"][dataset_name] = {"status": "run", **meta, "results": results}

    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)
    (results_dir / "results.json").write_text(json.dumps(output, indent=2) + "\n")
    if rows:
        with (results_dir / "results.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    print(f"Wrote {results_dir / 'results.json'}")
    print(f"Wrote {results_dir / 'results.csv'}")


if __name__ == "__main__":
    main()
