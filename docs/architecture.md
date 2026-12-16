# DART-Flow architecture flow

![DART-Flow architecture](assets/architecture.svg)

Per-record flow as implemented in this lab (`src/dart_flow/pipeline.py`).
The five components are cooperating stages in sequence, not independent
autonomous agents. Thresholds, epsilon, regret budget, costs and corruption
rates are lab simulation choices, not paper parameters.

```mermaid
flowchart LR
    SRC["Data sources<br/>NAB · UCI Electricity subset · NYC Taxi hourly<br/>(Yahoo S5 not run, access gated)"] --> CTX["Record context<br/>clean reference decision +<br/>corrupted observed value (seed 42)"]
    CTX --> DSME["1. DSME<br/>Decision Sensitivity Mapping Engine<br/>Eq. (2)"]
    DSME --> RB["2. Regret-Budget Allocation Controller<br/>inverse-sensitivity split<br/>Eqs. (5), (6)"]
    RB --> AFPE["3. AFPE<br/>Adaptive Fidelity Processing Engine<br/>cheapest config meeting limits, Eq. (7)"]
    AFPE --> DICE{"4. DICE<br/>E_D,t ≤ ε_t ?<br/>Eq. (4)"}
    DICE -- pass --> OUT["Certified output<br/>Decision-Invariance Certificate"]
    DICE -- fail --> CRVE["5. CRVE<br/>Counterfactual Recovery and Validation Engine<br/>regret + cost search, Eq. (8)<br/>fallback: retain reference snapshot"]
    CRVE --> OUT
    CRVE -. "validation feedback, Eq. (10)" .-> AFPE
    OUT --> EVAL["Evaluation, Eq. (9)<br/>accuracy · invariance · regret · latency ·<br/>throughput · cost · failures · recovery<br/>vs 4 baselines"]
```

| Stage | Module | Runs |
| --- | --- | --- |
| DSME | `components/dsme.py` | every record |
| Regret-Budget Allocation Controller | `components/regret_budget.py` | every record |
| AFPE | `components/afpe.py` | every record |
| DICE | `components/dice.py` | every record |
| CRVE | `components/crve.py` | only when DICE certification fails |
| Validation feedback | `pipeline.py` | after 20 consecutive failures |
