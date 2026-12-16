from dataclasses import dataclass


@dataclass
class RecordContext:
    value: float  # observed, possibly corrupted pipeline input
    rolling_mean: float
    median: float
    q01: float
    q90: float
    q95: float
    q99: float
    iqr: float
    reference_value: float | None = None  # clean reference value

    def score(self, value: float) -> float:
        scale = max(self.q90 - self.median, 1e-9)
        return (value - self.median) / scale

    @property
    def reference_score(self) -> float:
        clean = self.value if self.reference_value is None else self.reference_value
        return self.score(clean)

    @property
    def reference_decision(self) -> int:
        return int(self.reference_score >= 1.0)


@dataclass(frozen=True)
class ProcessingConfig:
    name: str
    cost: float
    description: str


CONFIGS = [
    ProcessingConfig("aggressive", 0.30, "Drop high outliers to rolling mean, then smooth"),
    ProcessingConfig("quantized", 0.45, "Round value to a coarse bucket"),
    ProcessingConfig("smoothed", 0.60, "Average value with rolling mean"),
    ProcessingConfig("cleaned", 0.85, "Clip value to 1st and 99th percentiles"),
    ProcessingConfig("full", 1.00, "Retain reference value"),
]


def apply_config(ctx: RecordContext, config_name: str) -> float:
    x = ctx.value
    if config_name == "full":
        return x
    if config_name == "cleaned":
        return min(max(x, ctx.q01), ctx.q99)
    if config_name == "smoothed":
        return 0.5 * x + 0.5 * ctx.rolling_mean
    if config_name == "quantized":
        bucket = max(ctx.iqr * 0.25, 1e-9)
        return round(x / bucket) * bucket
    if config_name == "aggressive":
        base = ctx.rolling_mean if x > ctx.q95 else x
        return 0.5 * base + 0.5 * ctx.rolling_mean
    raise ValueError(f"Unknown config: {config_name}")
