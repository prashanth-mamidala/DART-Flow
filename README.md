# DART-Flow

Paper: **AI-Driven Data Engineering Pipelines for Real-Time Data Processing and Decision Support**

Author: **Prashanth Mamidala, Independent Researcher**

DART-Flow, Decision-Aware Regret-Triggered Dataflow Technology, asks
whether processed data still leads to the same downstream decision. It
spends extra compute only where a changed decision would matter.

This repository is a transparent, reproducible Python simulation of the
paper process. It is not a claim to reproduce the paper headline numbers.
Measured results from this code are reported separately below.

## Architecture

![DART-Flow architecture flow](docs/assets/architecture.svg)

See [docs/architecture.md](docs/architecture.md) for the Mermaid version and the stage-to-module map.

## Five components

1. **DSME, Decision Sensitivity Mapping Engine**: estimates which
   attributes can move the decision, using a perturbation ratio.
2. **DICE, Decision-Invariance Certification Engine**: compares reference
   and processed decision scores. If deviation E_D,t is at or below
   epsilon_t, it issues a Decision-Invariance Certificate.
3. **Regret-Budget Allocation Controller**: regret is utility lost versus
   the reference decision. The total regret budget is split across stages
   with inverse sensitivity weights, so sensitive stages get a stricter
   budget. This is not role-based access control.
4. **AFPE, Adaptive Fidelity Processing Engine**: picks the cheapest
   processing configuration predicted to satisfy invariance and regret
   limits.
5. **CRVE, Counterfactual Recovery and Validation Engine**: if
   certification fails, tries alternative configurations that minimize
   regret plus cost. If none passes, retains reference data.

Components run in sequence per record: DSME, budget allocation, AFPE,
DICE, then CRVE only on failure. They are cooperating components, not
independent autonomous agents.

## Equations summary

See [docs/formulas.md](docs/formulas.md) for the full map from Eqs. (2),
(4), (5), (6), (7), (8), (9), and (10) to code modules and plain-language
meaning. Forms there are plain-language forms from the presentation prep
notes, not invented exact paper formulas.

- Eq. (2): sensitivity as a perturbation ratio.
- Eq. (4): certificate when E_D,t is at or below epsilon_t.
- Eq. (5): regret as utility lost versus the reference decision.
- Eq. (6): inverse-sensitivity regret budget allocation.
- Eq. (7): cheapest fidelity predicted to satisfy the limits.
- Eq. (8): recovery by regret plus cost, with reference fallback.
- Eq. (9): minimize weighted cost plus latency plus regret.
- Eq. (10): update parameters from validation feedback.

## Datasets

All four datasets named in the paper are in the repository structure.

| Dataset | Status in this run | Sample used | Decision task |
| --- | --- | --- | --- |
| NAB | Run | Three public series from numenta/NAB: machine temperature system failure, exchange-2 CPC, EC2 CPU utilization. Each normalized by its own median and IQR, concatenated, capped at 20,000 records | Alert at 90th percentile normalized score |
| Yahoo Webscope S5 | Not run | No sample. Yahoo requires a signed Data Sharing Agreement, and the YahooResearch Hugging Face mirror requires login and accepting conditions. No credentials, agreement, or unauthorized mirror were used | Planned anomaly alert on A1Benchmark |
| UCI Electricity Load Diagrams | Run on documented subset | LSTNet/GluonTS hourly aggregated subset derived from the UCI source, matrix 26,304 by 321. First 10 clients and first 2,000 hours, each client normalized, 20,000 records. Original UCI zip is about 249 MB and was not downloaded in full | High demand alert at 90th percentile |
| NYC Taxi Trip Data | Run | NYC TLC yellow taxi January 2024 Parquet, 2,964,624 trips in file, filtered to January 2024 and aggregated to 744 hourly pickup counts | High demand hour alert at 90th percentile |

## Simulation choices

These choices are explicit in code and are not claimed to be unpublished
paper parameters.

- Reference score is normalized so the decision threshold is 1.0 at the
  90th percentile.
- Epsilon is 0.20 in normalized score units.
- Total regret budget is 0.02.
- Utility is 1.0 when the processed decision matches the reference
  decision. A flipped decision loses at least 0.5.
- Deterministic corruption is injected with seed 42: Gaussian noise with
  standard deviation 0.12 times IQR, 5 percent missing values imputed by
  rolling mean, and 3 percent delayed records. Reference decisions use
  clean values.
- Processing configurations and cost units: aggressive 0.30, quantized
  0.45, smoothed 0.60, cleaned 0.85, full 1.00. DART-Flow adds 0.08
  component overhead. AI adaptive adds 0.04. Recovery reprocessing cost
  is counted in addition to the failed first pass.
- CRVE final fallback retains reference data, which assumes a reference
  snapshot is retained for certification and recovery.

## Baselines

- Conventional ETL: cleaned configuration for every record.
- Rule-based pipeline: cleaned above the 95th percentile, quantized
  otherwise.
- Standard stream processing: smoothed configuration for every record.
- AI-based adaptive pipeline: fidelity chosen by sensitivity tier, with
  no certificate and no recovery.
- DART-Flow: DSME, budget allocation, AFPE, DICE, and CRVE.

## How to run

```bash
python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest tests -q
PYTHONPATH=src .venv/bin/python -m dart_flow.experiment
```

Downloads are cached under `data/cache/` and are gitignored. Outputs are
written to `results/results.json`, `results/results.csv`, and the console
log can be saved as `results/run.log`.

## Worked examples: see where every decision changes

To physically walk one record at a time through the pipeline code, read
[docs/examples.md](docs/examples.md). It has 15 worked examples per runnable
dataset (NAB, UCI Electricity subset, NYC Taxi), selected deterministically
across five categories: normal certificate pass, high Eq. (2) sensitivity,
Eq. (4) certificate failure with Eq. (8) recovery, first-pass decision flip,
and final decision changed near the threshold. Yahoo Webscope S5 is not
traced because access is gated, as stated above.

Each example shows, in order: reference value, score, and decision; observed
corrupted input; Eq. (2) sensitivity; Eq. (6) stage regret budgets; Eq. (7)
fidelity chosen; first processed value and decision; Eq. (4) deviation versus
epsilon, pass or fail; Eq. (5) regret; Eq. (8) recovery action; and the final
decision, preserved or changed, with cost units. A chart per dataset plots
first-pass deviation against the epsilon certificate limit.

Regenerate the examples and machine-readable traces with:

```bash
PYTHONPATH=src .venv/bin/python -m dart_flow.traces
```

Outputs: `docs/examples.md`, `docs/assets/trace-<dataset>.svg`,
`results/traces/<dataset>.csv`, and `results/traces/traces.json`. Generation
is deterministic with the configured seed. Do not edit example numbers by
hand; regenerate so the document matches the trace files.

Read the honest notes at the top of `docs/examples.md` before presenting
from it. In this simulation AFPE chooses full fidelity on traced records,
CRVE failure recovery falls back to the retained reference value, a
certificate pass near the threshold can still change the decision label, and
the Eq. (6) split is constant across records because stage sensitivities are
fixed ratios. These are simulation limits, separate from the paper headline
numbers below.

## Measured results from this repository run

Latency and throughput below are measured Python loop values on this
machine and are not comparable to the paper system latency. Overhead is
mean cost units versus standard stream processing.

### NAB, 20,000 records

| Method | Accuracy % | Invariance % | Regret | Latency ms/record | Throughput records/sec | Overhead % | Recovery % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conventional ETL | 97.66 | 85.95 | 0.0135 | 0.0072 | 138,123.3 | 41.67 | n/a |
| Rule-based | 97.42 | 79.72 | 0.0151 | 0.0079 | 126,545.8 | -21.55 | n/a |
| Standard stream | 98.02 | 85.32 | 0.0112 | 0.0072 | 138,620.0 | 0.00 | n/a |
| AI adaptive | 97.92 | 84.61 | 0.0118 | 0.0075 | 133,924.0 | -31.43 | n/a |
| DART-Flow | 98.40 | 100.00 | 0.0089 | 0.0139 | 71,966.2 | 103.43 | 100.00 |

DART-Flow certification failures: 2,811.

### UCI Electricity subset, 20,000 records

| Method | Accuracy % | Invariance % | Regret | Latency ms/record | Throughput records/sec | Overhead % | Recovery % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conventional ETL | 97.52 | 92.77 | 0.0149 | 0.0074 | 135,542.8 | 41.67 | n/a |
| Rule-based | 97.50 | 90.81 | 0.0149 | 0.0076 | 132,267.3 | -21.90 | n/a |
| Standard stream | 92.22 | 53.05 | 0.0564 | 0.0072 | 139,233.5 | 0.00 | n/a |
| AI adaptive | 90.44 | 55.66 | 0.0760 | 0.0073 | 136,307.5 | -34.78 | n/a |
| DART-Flow | 98.31 | 100.00 | 0.0090 | 0.0171 | 58,627.3 | 91.33 | 100.00 |

DART-Flow certification failures: 1,360.

### NYC Taxi hourly counts, 744 records

| Method | Accuracy % | Invariance % | Regret | Latency ms/record | Throughput records/sec | Overhead % | Recovery % |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Conventional ETL | 95.16 | 60.22 | 0.0310 | 0.0076 | 132,421.3 | 41.67 | n/a |
| Rule-based | 95.30 | 48.92 | 0.0299 | 0.0079 | 127,161.2 | -21.33 | n/a |
| Standard stream | 90.19 | 18.41 | 0.0728 | 0.0070 | 143,796.6 | 0.00 | n/a |
| AI adaptive | 90.19 | 22.04 | 0.0740 | 0.0074 | 134,518.2 | -29.40 | n/a |
| DART-Flow | 98.52 | 100.00 | 0.0082 | 0.0143 | 70,024.7 | 151.92 | 100.00 |

DART-Flow certification failures: 321.

### Yahoo Webscope S5

Not run, for the access reason stated in the dataset table. No metrics
are reported for Yahoo S5 in this run.

## Paper headline numbers, kept separate

The paper Table 3 headline, from the presentation prep notes, is:
97.20 percent decision accuracy, 98.10 percent invariance rate, 0.019
decision regret, 42.60 ms latency, 18,900 records per second, and 13.20
percent computational overhead. Recovery effectiveness in the ablation
notes is 96.40 percent.

This repository run does not reproduce those numbers. In this simulation
DART-Flow invariance and recovery reach 100 percent by construction when
CRVE falls back to retained reference data, while cost overhead is far
higher than the paper headline because failed first passes and recovery
reprocessing are both counted in cost units. Latency here is a Python
loop measurement, not the paper system measurement.

## Repository structure

```text
configs/                 Default experiment configuration
data/cache/              Downloaded data cache, gitignored
docs/formulas.md         Equation to code map
docs/examples.md         15 worked decision traces per runnable dataset
docs/assets/             Trace charts, deviation versus epsilon
results/                 results.json, results.csv, run.log
results/traces/          Per-example CSV traces and traces.json
src/dart_flow/
  components/            DSME, DICE, budget controller, AFPE, CRVE
  data/loaders.py        Four dataset loaders and access status
  config.py              Experiment parameters
  pipeline.py            DART-Flow and baseline methods
  experiment.py          Experiment runner
  traces.py              Per-record trace replay and example generation
tests/                   Component, pipeline, and trace tests
```

## Limits

- This is a simulation with chosen epsilon, utility, corruption, cost
  units, and decision tasks. The paper prep notes do not give one utility
  function, numeric epsilon, per-dataset breakdown, hardware, variance,
  or significance reporting, so none are invented here as paper facts.
- Yahoo Webscope S5 was not run because access is gated by agreement.
- UCI Electricity used a documented hourly aggregated subset, not the
  full 249 MB UCI zip.
- NAB used three named series, not the full benchmark, and official NAB
  scoring profiles were not used.
- NYC Taxi used hourly pickup counts, not trip-level decisions.
- Reference retention in CRVE can make invariance look perfect. The cost
  of that retention and reprocessing must be read with the result.
- No MAE or RMSE values are claimed.
