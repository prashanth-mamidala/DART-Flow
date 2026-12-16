from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentConfig:
    """Transparent simulation parameters chosen for this repository run.

    These values are not claimed to be the paper's unpublished parameters.
    epsilon is in normalized decision-score units. The reference score is
    scaled so that the decision threshold is 1.0 at the 90th percentile.
    """

    epsilon: float = 0.20
    total_regret_budget: float = 0.02
    decision_quantile: float = 0.90
    rolling_window: int = 24
    seed: int = 42
    max_records_per_dataset: int = 20000
