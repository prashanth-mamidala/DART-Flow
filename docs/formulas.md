# DART-Flow formulas, plain-language map

This document maps the paper equation numbers, as summarized in the
presentation prep notes, to code modules in this repository. The forms
below are plain-language forms, not invented exact paper formulas. Where
the prep notes do not give an exact formula, this document says so and
states the transparent simulation choice used in code.

## Eq. (2), DSME sensitivity

Plain-language meaning: sensitivity is a perturbation ratio. Change an
attribute a little, measure how much the decision score moves, and divide
by the size of the change. Attributes that can move the decision get a
higher sensitivity.

Code: `src/dart_flow/components/dsme.py`, function `sensitivity`.
Simulation choice: perturbation is 1 percent of the interquartile range,
combined with closeness to the decision threshold. Output is scaled to
the range 0 to 1.

Thursday line: Eq. (2) asks, if this value moves a little, does the
decision move a lot?

## Eq. (4), DICE invariance certificate

Plain-language meaning: compare the reference decision score with the
processed decision score. If deviation E_D,t is at or below tolerance
epsilon_t, issue a Decision-Invariance Certificate.

Code: `src/dart_flow/components/dice.py`, functions `deviation` and
`certify`.
Simulation choice: epsilon is 0.20 in normalized score units, where the
decision threshold is 1.0 at the 90th percentile. The paper prep notes do
not give a numeric epsilon, so do not present 0.20 as the paper value.

Thursday line: Eq. (4) is the safety check. Same decision within
tolerance, or no certificate.

## Eq. (5), regret

Plain-language meaning: regret is utility lost versus the reference
decision. If processing changes the decision, utility drops and regret
rises.

Code: `src/dart_flow/components/regret_budget.py`, functions `utility`
and `regret`.
Simulation choice: utility is 1.0 when the processed decision matches the
reference decision. A flipped decision loses at least 0.5, and more when
the reference decision was confident.

Thursday line: Eq. (5) prices a wrong decision, not just a changed value.

## Eq. (6), regret budget allocation

Plain-language meaning: split the total regret budget across pipeline
stages with inverse sensitivity weights. Sensitive stages get a stricter,
smaller budget. Less sensitive stages can spend more.

Code: `src/dart_flow/components/regret_budget.py`, function
`allocate_budget`.
Simulation choice: total budget 0.02, three stages with sensitivities
scaled from the record sensitivity. This controller is the
Regret-Budget Allocation Controller. It is not role-based access control.

Thursday line: Eq. (6) spends the risk budget where the decision is
fragile, and saves where it is robust.

## Eq. (7), AFPE fidelity choice

Plain-language meaning: pick the cheapest, fastest, lowest-uncertainty
processing configuration that still satisfies invariance and regret
limits.

Code: `src/dart_flow/components/afpe.py`, function `choose_config`.
Simulation choice: configurations are aggressive, quantized, smoothed,
cleaned, and full, with cost units 0.30, 0.45, 0.60, 0.85, and 1.00.
Prediction uses a nominal deviation factor per configuration scaled by
local volatility, so prediction can be optimistic and DICE can fail it.

Thursday line: Eq. (7) is the cost saver. Low fidelity only when the
decision can afford it.

## Eq. (8), CRVE recovery

Plain-language meaning: if certification fails, try alternative
configurations that minimize regret plus cost. If none passes, retain
reference data or reprocess at higher fidelity.

Code: `src/dart_flow/components/crve.py`, function `recover`.
Simulation choice: candidates are higher-cost configurations sorted by
regret plus 0.1 times cost. Full fidelity is the final fallback.

Thursday line: Eq. (8) is the recovery path when the safety check fails.

## Eq. (9), overall objective

Plain-language meaning: minimize weighted cost plus latency plus regret.
The system does not optimize speed alone.

Code: `src/dart_flow/pipeline.py`, method `run_method`, with cost units,
measured latency, and mean regret reported per method.
Simulation choice: weights are implicit in configuration costs and the
component overhead added for AI adaptive and DART-Flow. Exact paper
weights are not in the prep notes.

Thursday line: Eq. (9) says cheap and fast only counts if regret stays
low.

## Eq. (10), feedback update

Plain-language meaning: update parameters from validation feedback, so
the system adapts when certification keeps failing.

Code: `src/dart_flow/pipeline.py`, DART-Flow branch in `run_method`.
Simulation choice: after 20 consecutive certification failures, epsilon
for AFPE prediction tightens by 5 percent, down to a floor of 0.05. The
DICE certificate threshold itself stays at the configured epsilon.

Thursday line: Eq. (10) closes the loop. Failures make the next choice
more careful.

## Sequential or parallel?

In this implementation the components run in sequence per record: DSME,
then budget allocation, then AFPE, then DICE, then CRVE only on failure.
They are cooperating components, not independent autonomous agents.
