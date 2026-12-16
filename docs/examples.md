# DART-Flow worked examples: where every decision changes

Generated deterministically by `python -m dart_flow.traces`. Do not edit
numbers by hand. Regenerate instead, so this document always matches the
machine-readable traces in `results/traces/`.

Each example replays one record through the pipeline code in order:
reference decision, Eq. (2) sensitivity, Eq. (6) regret budget, Eq. (7)
fidelity choice, Eq. (4) certificate, Eq. (5) regret, Eq. (8) recovery,
and the final decision. Decision score threshold is 1.0 at the 90th
percentile. Simulation epsilon is 0.20 and total regret
budget is 0.02. These are transparent
simulation choices, not claimed paper parameters.

Honest reading notes:

- AFPE prediction in this simulation is conservative, so Eq. (7) chooses
  full fidelity on the traced records. When Eq. (4) still fails because
  the observed input was corrupted, CRVE has no higher-cost configuration
  left and falls back to the retained reference value. That is why
  recovery restores the reference decision in failure examples, and why
  measured cost overhead is high. Read the cost units with each example.
- A certificate pass does not guarantee the same decision. Near the
  threshold, a deviation within epsilon can still cross score 1.0. The
  final_decision_changed examples show that physically.
- Regret in this simulation is 0 when the decision label matches, even
  if the score moved within tolerance. A flipped label carries regret.
- Eq. (6) budget split is constant across traced records in this
  simulation, because stage sensitivities are fixed ratios of the
  record sensitivity (1.0, 0.8, 0.6) and inverse weights normalize
  out. The inverse-sensitivity rule is in code, but per-record budget
  adaptation is not yet demonstrated. Do not claim it live.
- Yahoo Webscope S5 is not traced. Access requires a signed Yahoo Data
  Sharing Agreement and the mirror requires login and accepting
  conditions. No unauthorized mirror was used.
- These measured simulation traces do not reproduce the paper headline
  numbers. Paper numbers stay separate in the README.

## NAB

Values are in normalized units (each series normalized by its own median and IQR before pooling). Decision task: "alert" when the reference score reaches 1.0.
Full replay: 20000 records, 2811 certificate failures, 469 first-pass decision flips, 320 final decisions changed. Worked examples below: 15.

![NAB trace chart](assets/trace-nab.svg)

| # | Example | Record | Category | Ref score | Sensitivity Eq. (2) | Fidelity Eq. (7) | Deviation Eq. (4) | Cert | Regret Eq. (5) first to final | Recovery Eq. (8) | Final decision |
| ---: | --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- | --- | --- |
| 1 | nab-01 | 0 | normal_pass | -1.4109 | 0.0766 | full | 0.0406 | PASS | 0.0000 to 0.0000 | none | preserved |
| 2 | nab-02 | 10110 | normal_pass | 0.4279 | 0.2590 | full | 0.0574 | PASS | 0.0000 to 0.0000 | none | preserved |
| 3 | nab-03 | 19983 | normal_pass | 1.2529 | 0.4416 | full | 0.0745 | PASS | 0.0000 to 0.0000 | none | preserved |
| 4 | nab-04 | 2388 | high_sensitivity | 0.9613 | 0.8377 | full | 0.1157 | PASS | 0.5387 to 0.5387 | none | CHANGED |
| 5 | nab-05 | 8557 | high_sensitivity | 0.9668 | 0.8575 | full | 0.1509 | PASS | 0.5332 to 0.5332 | none | CHANGED |
| 6 | nab-06 | 19992 | high_sensitivity | 1.0346 | 0.8525 | full | 0.0587 | PASS | 0.0000 to 0.0000 | none | preserved |
| 7 | nab-07 | 2 | certificate_failure_recovery | -1.1987 | 0.0834 | full | 0.2600 | FAIL | 0.0000 to 0.0000 | full | preserved |
| 8 | nab-08 | 10152 | certificate_failure_recovery | 0.4885 | 0.2811 | full | 0.2122 | FAIL | 0.0000 to 0.0000 | full | preserved |
| 9 | nab-09 | 19997 | certificate_failure_recovery | 1.0893 | 0.6914 | full | 0.2043 | FAIL | 0.5893 to 0.0000 | full | preserved |
| 10 | nab-10 | 2392 | first_pass_decision_flip | 0.9912 | 0.9578 | full | 0.0329 | PASS | 0.5088 to 0.5088 | none | CHANGED |
| 11 | nab-11 | 8560 | first_pass_decision_flip | 1.0218 | 0.9016 | full | 0.2249 | FAIL | 0.5218 to 0.0000 | full | preserved |
| 12 | nab-12 | 19993 | first_pass_decision_flip | 1.0983 | 0.6705 | full | 0.1240 | PASS | 0.5983 to 0.5983 | none | CHANGED |
| 13 | nab-13 | 2393 | final_decision_changed | 1.0113 | 0.9466 | full | 0.0428 | PASS | 0.5113 to 0.5113 | none | CHANGED |
| 14 | nab-14 | 6929 | final_decision_changed | 0.9892 | 0.9488 | full | 0.1303 | PASS | 0.5108 to 0.5108 | none | CHANGED |
| 15 | nab-15 | 19991 | final_decision_changed | 1.0444 | 0.8184 | full | 0.0733 | PASS | 0.5444 to 0.5444 | none | CHANGED |

### Step by step

#### nab-01 record 0 (normal_pass)

1. Reference: value -1.4119, score -1.4109, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -1.3742, score -1.3703.
2. Eq. (2) DSME sensitivity: 0.0766. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005288, 0.006610, 0.008102], stage 1 regret limit 0.005288 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -1.3742, score -1.3703, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.0406 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value -1.3742, score -1.3703, decision "no alert", final deviation 0.0406, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nab-02 record 10110 (normal_pass)

1. Reference: value 0.2969, score 0.4279, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.3502, score 0.4852.
2. Eq. (2) DSME sensitivity: 0.2590. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.3502, score 0.4852, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.0574 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.3502, score 0.4852, decision "no alert", final deviation 0.0574, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nab-03 record 19983 (normal_pass)

1. Reference: value 1.0636, score 1.2529, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.1329, score 1.3275.
2. Eq. (2) DSME sensitivity: 0.4416. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.1329, score 1.3275, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.0745 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.1329, score 1.3275, decision "alert", final deviation 0.0745, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nab-04 record 2388 (high_sensitivity)

1. Reference: value 0.7926, score 0.9613, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.9001, score 1.0770.
2. Eq. (2) DSME sensitivity: 0.8377. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.9001, score 1.0770, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.1157 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5387.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.9001, score 1.0770, decision "alert", final deviation 0.1157, final regret 0.5387, cost units 1.08. Decision CHANGED versus reference.

#### nab-05 record 8557 (high_sensitivity)

1. Reference: value 0.7977, score 0.9668, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.9379, score 1.1177.
2. Eq. (2) DSME sensitivity: 0.8575. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.9379, score 1.1177, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.1509 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5332.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.9379, score 1.1177, decision "alert", final deviation 0.1509, final regret 0.5332, cost units 1.08. Decision CHANGED versus reference.

#### nab-06 record 19992 (high_sensitivity)

1. Reference: value 0.8607, score 1.0346, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.9153, score 1.0933.
2. Eq. (2) DSME sensitivity: 0.8525. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.9153, score 1.0933, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.0587 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.9153, score 1.0933, decision "alert", final deviation 0.0587, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nab-07 record 2 (certificate_failure_recovery)

1. Reference: value -1.2147, score -1.1987, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -1.4563, score -1.4587.
2. Eq. (2) DSME sensitivity: 0.0834. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -1.4563, score -1.4587, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.2600 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value -1.2147, score -1.1987, decision "no alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nab-08 record 10152 (certificate_failure_recovery)

1. Reference: value 0.3532, score 0.4885, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.1560, score 0.2762.
2. Eq. (2) DSME sensitivity: 0.2811. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.1560, score 0.2762, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.2122 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 0.3532, score 0.4885, decision "no alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nab-09 record 19997 (certificate_failure_recovery)

1. Reference: value 0.9115, score 1.0893, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.7217, score 0.8850.
2. Eq. (2) DSME sensitivity: 0.6914. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.7217, score 0.8850, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.2043 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.5893.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 0.9115, score 1.0893, decision "alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nab-10 record 2392 (first_pass_decision_flip)

1. Reference: value 0.8204, score 0.9912, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.8510, score 1.0241.
2. Eq. (2) DSME sensitivity: 0.9578. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.8510, score 1.0241, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.0329 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5088.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.8510, score 1.0241, decision "alert", final deviation 0.0329, final regret 0.5088, cost units 1.08. Decision CHANGED versus reference.

#### nab-11 record 8560 (first_pass_decision_flip)

1. Reference: value 0.8488, score 1.0218, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.6399, score 0.7969.
2. Eq. (2) DSME sensitivity: 0.9016. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.6399, score 0.7969, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.2249 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.5218.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 0.8488, score 1.0218, decision "alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nab-12 record 19993 (first_pass_decision_flip)

1. Reference: value 0.9199, score 1.0983, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.8047, score 0.9743.
2. Eq. (2) DSME sensitivity: 0.6705. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.8047, score 0.9743, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.1240 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5983.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.8047, score 0.9743, decision "no alert", final deviation 0.1240, final regret 0.5983, cost units 1.08. Decision CHANGED versus reference.

#### nab-13 record 2393 (final_decision_changed)

1. Reference: value 0.8390, score 1.0113, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.7992, score 0.9684.
2. Eq. (2) DSME sensitivity: 0.9466. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.7992, score 0.9684, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.0428 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5113.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.7992, score 0.9684, decision "no alert", final deviation 0.0428, final regret 0.5113, cost units 1.08. Decision CHANGED versus reference.

#### nab-14 record 6929 (final_decision_changed)

1. Reference: value 0.8186, score 0.9892, decision "no alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.9396, score 1.1195.
2. Eq. (2) DSME sensitivity: 0.9488. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.9396, score 1.1195, decision "alert".
6. Eq. (4) DICE: deviation E_D,t 0.1303 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5108.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.9396, score 1.1195, decision "alert", final deviation 0.1303, final regret 0.5108, cost units 1.08. Decision CHANGED versus reference.

#### nab-15 record 19991 (final_decision_changed)

1. Reference: value 0.8698, score 1.0444, decision "alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.8017, score 0.9711.
2. Eq. (2) DSME sensitivity: 0.8184. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.8017, score 0.9711, decision "no alert".
6. Eq. (4) DICE: deviation E_D,t 0.0733 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5444.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.8017, score 0.9711, decision "no alert", final deviation 0.0733, final regret 0.5444, cost units 1.08. Decision CHANGED versus reference.

## UCI Electricity subset

Values are in normalized units (each client normalized by its own median and IQR before pooling). Decision task: "high demand alert" when the reference score reaches 1.0.
Full replay: 20000 records, 1360 certificate failures, 497 first-pass decision flips, 337 final decisions changed. Worked examples below: 15.

![UCI Electricity subset trace chart](assets/trace-uci_electricity.svg)

| # | Example | Record | Category | Ref score | Sensitivity Eq. (2) | Fidelity Eq. (7) | Deviation Eq. (4) | Cert | Regret Eq. (5) first to final | Recovery Eq. (8) | Final decision |
| ---: | --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- | --- | --- |
| 1 | uci_electricity-01 | 0 | normal_pass | -0.5804 | 0.0972 | full | 0.0267 | PASS | 0.0000 to 0.0000 | none | preserved |
| 2 | uci_electricity-02 | 10000 | normal_pass | 0.5370 | 0.2611 | full | 0.0384 | PASS | 0.0000 to 0.0000 | none | preserved |
| 3 | uci_electricity-03 | 19997 | normal_pass | -0.5742 | 0.0976 | full | 0.1346 | PASS | 0.0000 to 0.0000 | none | preserved |
| 4 | uci_electricity-04 | 2013 | high_sensitivity | 0.9923 | 0.8337 | full | 0.0287 | PASS | 0.5077 to 0.5077 | none | CHANGED |
| 5 | uci_electricity-05 | 5158 | high_sensitivity | 0.9844 | 0.8030 | full | 0.0786 | PASS | 0.0000 to 0.0000 | none | preserved |
| 6 | uci_electricity-06 | 19813 | high_sensitivity | 1.0081 | 0.8318 | full | 0.0318 | PASS | 0.5081 to 0.5081 | none | CHANGED |
| 7 | uci_electricity-07 | 13 | certificate_failure_recovery | -0.6415 | 0.0940 | full | 0.2095 | FAIL | 0.0000 to 0.0000 | full | preserved |
| 8 | uci_electricity-08 | 10980 | certificate_failure_recovery | 1.6639 | 0.2004 | full | 1.2916 | FAIL | 1.0000 to 0.0000 | full | preserved |
| 9 | uci_electricity-09 | 19999 | certificate_failure_recovery | -0.8880 | 0.0829 | full | 0.8301 | FAIL | 0.0000 to 0.0000 | full | preserved |
| 10 | uci_electricity-10 | 374 | first_pass_decision_flip | 1.0234 | 0.7752 | full | 0.1001 | PASS | 0.5234 to 0.5234 | none | CHANGED |
| 11 | uci_electricity-11 | 7246 | first_pass_decision_flip | 1.1498 | 0.4950 | full | 0.8210 | FAIL | 0.6498 to 0.0000 | full | preserved |
| 12 | uci_electricity-12 | 19724 | first_pass_decision_flip | 2.1765 | 0.1258 | full | 2.3103 | FAIL | 1.0000 to 0.0000 | full | preserved |
| 13 | uci_electricity-13 | 2154 | final_decision_changed | 0.9140 | 0.6053 | full | 0.1326 | PASS | 0.5860 to 0.5860 | none | CHANGED |
| 14 | uci_electricity-14 | 5296 | final_decision_changed | 1.0103 | 0.8234 | full | 0.0406 | PASS | 0.5103 to 0.5103 | none | CHANGED |
| 15 | uci_electricity-15 | 19555 | final_decision_changed | 1.0215 | 0.7817 | full | 0.0795 | PASS | 0.5215 to 0.5215 | none | CHANGED |

### Step by step

#### uci_electricity-01 record 0 (normal_pass)

1. Reference: value -0.7170, score -0.5804, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -0.6839, score -0.5537.
2. Eq. (2) DSME sensitivity: 0.0972. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -0.6839, score -0.5537, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0267 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value -0.6839, score -0.5537, decision "normal demand", final deviation 0.0267, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### uci_electricity-02 record 10000 (normal_pass)

1. Reference: value 0.6634, score 0.5370, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.7108, score 0.5754.
2. Eq. (2) DSME sensitivity: 0.2611. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.7108, score 0.5754, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0384 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 0.7108, score 0.5754, decision "normal demand", final deviation 0.0384, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### uci_electricity-03 record 19997 (normal_pass)

1. Reference: value -0.7093, score -0.5742, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -0.8755, score -0.7088.
2. Eq. (2) DSME sensitivity: 0.0976. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -0.8755, score -0.7088, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.1346 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value -0.8755, score -0.7088, decision "normal demand", final deviation 0.1346, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### uci_electricity-04 record 2013 (high_sensitivity)

1. Reference: value 1.2258, score 0.9923, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.2613, score 1.0211.
2. Eq. (2) DSME sensitivity: 0.8337. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.2613, score 1.0211, decision "high demand alert".
6. Eq. (4) DICE: deviation E_D,t 0.0287 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5077.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.2613, score 1.0211, decision "high demand alert", final deviation 0.0287, final regret 0.5077, cost units 1.08. Decision CHANGED versus reference.

#### uci_electricity-05 record 5158 (high_sensitivity)

1. Reference: value 1.2160, score 0.9844, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.1189, score 0.9058.
2. Eq. (2) DSME sensitivity: 0.8030. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.1189, score 0.9058, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0786 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.1189, score 0.9058, decision "normal demand", final deviation 0.0786, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### uci_electricity-06 record 19813 (high_sensitivity)

1. Reference: value 1.2454, score 1.0081, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.2060, score 0.9763.
2. Eq. (2) DSME sensitivity: 0.8318. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.2060, score 0.9763, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0318 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5081.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.2060, score 0.9763, decision "normal demand", final deviation 0.0318, final regret 0.5081, cost units 1.08. Decision CHANGED versus reference.

#### uci_electricity-07 record 13 (certificate_failure_recovery)

1. Reference: value -0.7925, score -0.6415, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -0.5337, score -0.4320.
2. Eq. (2) DSME sensitivity: 0.0940. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -0.5337, score -0.4320, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.2095 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value -0.7925, score -0.6415, decision "normal demand", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### uci_electricity-08 record 10980 (certificate_failure_recovery)

1. Reference: value 2.0554, score 1.6639, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.4599, score 0.3723.
2. Eq. (2) DSME sensitivity: 0.2004. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.4599, score 0.3723, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 1.2916 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 1.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 2.0554, score 1.6639, decision "high demand alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### uci_electricity-09 record 19999 (certificate_failure_recovery)

1. Reference: value -1.0969, score -0.8880, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -0.0715, score -0.0579.
2. Eq. (2) DSME sensitivity: 0.0829. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005117, 0.006396, 0.008487], stage 1 regret limit 0.005117 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -0.0715, score -0.0579, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.8301 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value -1.0969, score -0.8880, decision "normal demand", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### uci_electricity-10 record 374 (first_pass_decision_flip)

1. Reference: value 1.2642, score 1.0234, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.1405, score 0.9233.
2. Eq. (2) DSME sensitivity: 0.7752. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.1405, score 0.9233, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.1001 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5234.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.1405, score 0.9233, decision "normal demand", final deviation 0.1001, final regret 0.5234, cost units 1.08. Decision CHANGED versus reference.

#### uci_electricity-11 record 7246 (first_pass_decision_flip)

1. Reference: value 1.4204, score 1.1498, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 0.4062, score 0.3288.
2. Eq. (2) DSME sensitivity: 0.4950. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 0.4062, score 0.3288, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.8210 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.6498.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 1.4204, score 1.1498, decision "high demand alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### uci_electricity-12 record 19724 (first_pass_decision_flip)

1. Reference: value 2.6887, score 2.1765, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value -0.1653, score -0.1338.
2. Eq. (2) DSME sensitivity: 0.1258. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value -0.1653, score -0.1338, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 2.3103 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 1.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 2.6887, score 2.1765, decision "high demand alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### uci_electricity-13 record 2154 (final_decision_changed)

1. Reference: value 1.1290, score 0.9140, decision "normal demand" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.2929, score 1.0466.
2. Eq. (2) DSME sensitivity: 0.6053. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.2929, score 1.0466, decision "high demand alert".
6. Eq. (4) DICE: deviation E_D,t 0.1326 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5860.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.2929, score 1.0466, decision "high demand alert", final deviation 0.1326, final regret 0.5860, cost units 1.08. Decision CHANGED versus reference.

#### uci_electricity-14 record 5296 (final_decision_changed)

1. Reference: value 1.2480, score 1.0103, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.1978, score 0.9697.
2. Eq. (2) DSME sensitivity: 0.8234. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.1978, score 0.9697, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0406 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5103.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.1978, score 0.9697, decision "normal demand", final deviation 0.0406, final regret 0.5103, cost units 1.08. Decision CHANGED versus reference.

#### uci_electricity-15 record 19555 (final_decision_changed)

1. Reference: value 1.2619, score 1.0215, decision "high demand alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 1.1636, score 0.9420.
2. Eq. (2) DSME sensitivity: 0.7817. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 1.1636, score 0.9420, decision "normal demand".
6. Eq. (4) DICE: deviation E_D,t 0.0795 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5215.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 1.1636, score 0.9420, decision "normal demand", final deviation 0.0795, final regret 0.5215, cost units 1.08. Decision CHANGED versus reference.

## NYC Taxi hourly counts

Values are in hourly pickup counts. Decision task: "high demand hour alert" when the reference score reaches 1.0.
Full replay: 744 records, 321 certificate failures, 36 first-pass decision flips, 11 final decisions changed. Worked examples below: 15.

![NYC Taxi hourly counts trace chart](assets/trace-nyc_taxi.svg)

| # | Example | Record | Category | Ref score | Sensitivity Eq. (2) | Fidelity Eq. (7) | Deviation Eq. (4) | Cert | Regret Eq. (5) first to final | Recovery Eq. (8) | Final decision |
| ---: | --- | ---: | --- | ---: | ---: | --- | ---: | --- | --- | --- | --- |
| 1 | nyc_taxi-01 | 1 | normal_pass | 1.3475 | 0.3653 | full | 0.1824 | PASS | 0.0000 to 0.0000 | none | preserved |
| 2 | nyc_taxi-02 | 354 | normal_pass | 0.3352 | 0.2313 | full | 0.1116 | PASS | 0.0000 to 0.0000 | none | preserved |
| 3 | nyc_taxi-03 | 743 | normal_pass | -0.7402 | 0.1031 | full | 0.0098 | PASS | 0.0000 to 0.0000 | none | preserved |
| 4 | nyc_taxi-04 | 0 | high_sensitivity | 0.9785 | 0.9028 | full | 0.0741 | PASS | 0.5215 to 0.5215 | none | CHANGED |
| 5 | nyc_taxi-05 | 423 | high_sensitivity | 1.0164 | 0.9243 | full | 0.0075 | PASS | 0.0000 to 0.0000 | none | preserved |
| 6 | nyc_taxi-06 | 741 | high_sensitivity | 0.9833 | 0.9230 | full | 0.1762 | PASS | 0.0000 to 0.0000 | none | preserved |
| 7 | nyc_taxi-07 | 2 | certificate_failure_recovery | 0.7957 | 0.4946 | full | 0.4743 | FAIL | 0.0000 to 0.0000 | full | preserved |
| 8 | nyc_taxi-08 | 377 | certificate_failure_recovery | 1.1088 | 0.6478 | full | 1.6316 | FAIL | 0.6088 to 0.0000 | full | preserved |
| 9 | nyc_taxi-09 | 734 | certificate_failure_recovery | 0.7475 | 0.4420 | full | 0.3687 | FAIL | 0.7525 to 0.0000 | full | preserved |
| 10 | nyc_taxi-10 | 115 | first_pass_decision_flip | 0.9386 | 0.7651 | full | 0.6120 | FAIL | 0.5614 to 0.0000 | full | preserved |
| 11 | nyc_taxi-11 | 430 | first_pass_decision_flip | 0.8482 | 0.5684 | full | 0.4632 | FAIL | 0.6518 to 0.0000 | full | preserved |
| 12 | nyc_taxi-12 | 739 | first_pass_decision_flip | 0.9911 | 0.9574 | full | 0.0221 | PASS | 0.5089 to 0.5089 | none | CHANGED |
| 13 | nyc_taxi-13 | 135 | final_decision_changed | 0.9867 | 0.9378 | full | 0.1146 | PASS | 0.5133 to 0.5133 | none | CHANGED |
| 14 | nyc_taxi-14 | 428 | final_decision_changed | 1.0665 | 0.7506 | full | 0.0793 | PASS | 0.5665 to 0.5665 | none | CHANGED |
| 15 | nyc_taxi-15 | 662 | final_decision_changed | 0.9070 | 0.6826 | full | 0.1833 | PASS | 0.5930 to 0.5930 | none | CHANGED |

### Step by step

#### nyc_taxi-01 record 1 (normal_pass)

1. Reference: value 7355.0000, score 1.3475, decision "high demand hour alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 7730.2556, score 1.5299.
2. Eq. (2) DSME sensitivity: 0.3653. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 7730.2556, score 1.5299, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.1824 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 7730.2556, score 1.5299, decision "high demand hour alert", final deviation 0.1824, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nyc_taxi-02 record 354 (normal_pass)

1. Reference: value 5273.0000, score 0.3352, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 5043.5614, score 0.2237.
2. Eq. (2) DSME sensitivity: 0.2313. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 5043.5614, score 0.2237, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 0.1116 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 5043.5614, score 0.2237, decision "normal hour", final deviation 0.1116, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nyc_taxi-03 record 743 (normal_pass)

1. Reference: value 3061.0000, score -0.7402, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 3081.1299, score -0.7304.
2. Eq. (2) DSME sensitivity: 0.1031. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 3081.1299, score -0.7304, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 0.0098 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 3081.1299, score -0.7304, decision "normal hour", final deviation 0.0098, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nyc_taxi-04 record 0 (high_sensitivity)

1. Reference: value 6596.0000, score 0.9785, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6748.3707, score 1.0525.
2. Eq. (2) DSME sensitivity: 0.9028. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6748.3707, score 1.0525, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.0741 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5215.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6748.3707, score 1.0525, decision "high demand hour alert", final deviation 0.0741, final regret 0.5215, cost units 1.08. Decision CHANGED versus reference.

#### nyc_taxi-05 record 423 (high_sensitivity)

1. Reference: value 6674.0000, score 1.0164, decision "high demand hour alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6689.4599, score 1.0239.
2. Eq. (2) DSME sensitivity: 0.9243. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6689.4599, score 1.0239, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.0075 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6689.4599, score 1.0239, decision "high demand hour alert", final deviation 0.0075, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nyc_taxi-06 record 741 (high_sensitivity)

1. Reference: value 6606.0000, score 0.9833, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6243.6655, score 0.8072.
2. Eq. (2) DSME sensitivity: 0.9230. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6243.6655, score 0.8072, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 0.1762 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6243.6655, score 0.8072, decision "normal hour", final deviation 0.1762, final regret 0.0000, cost units 1.08. Decision PRESERVED versus reference.

#### nyc_taxi-07 record 2 (certificate_failure_recovery)

1. Reference: value 6220.0000, score 0.7957, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 5244.4044, score 0.3213.
2. Eq. (2) DSME sensitivity: 0.4946. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 5244.4044, score 0.3213, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 0.4743 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.0000.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 6220.0000, score 0.7957, decision "normal hour", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nyc_taxi-08 record 377 (certificate_failure_recovery)

1. Reference: value 6864.0000, score 1.1088, decision "high demand hour alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 3508.0417, score -0.5229.
2. Eq. (2) DSME sensitivity: 0.6478. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 3508.0417, score -0.5229, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 1.6316 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.6088.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 6864.0000, score 1.1088, decision "high demand hour alert", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nyc_taxi-09 record 734 (certificate_failure_recovery)

1. Reference: value 6121.0000, score 0.7475, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6879.2807, score 1.1162.
2. Eq. (2) DSME sensitivity: 0.4420. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6879.2807, score 1.1162, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.3687 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.7525.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 6121.0000, score 0.7475, decision "normal hour", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nyc_taxi-10 record 115 (first_pass_decision_flip)

1. Reference: value 6514.0000, score 0.9386, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 7772.8377, score 1.5506.
2. Eq. (2) DSME sensitivity: 0.7651. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 7772.8377, score 1.5506, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.6120 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.5614.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 6514.0000, score 0.9386, decision "normal hour", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nyc_taxi-11 record 430 (first_pass_decision_flip)

1. Reference: value 6328.0000, score 0.8482, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 7280.6063, score 1.3113.
2. Eq. (2) DSME sensitivity: 0.5684. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 7280.6063, score 1.3113, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.4632 versus epsilon 0.20, certificate FAIL. Eq. (5) first-pass regret 0.6518.
7. Eq. (8) CRVE: CRVE tried higher-cost configurations, none certified, retained reference value at full fidelity.
8. Final: value 6328.0000, score 0.8482, decision "normal hour", final deviation 0.0000, final regret 0.0000, cost units 2.08. Decision PRESERVED versus reference.

#### nyc_taxi-12 record 739 (first_pass_decision_flip)

1. Reference: value 6622.0000, score 0.9911, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6667.3749, score 1.0132.
2. Eq. (2) DSME sensitivity: 0.9574. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6667.3749, score 1.0132, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.0221 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5089.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6667.3749, score 1.0132, decision "high demand hour alert", final deviation 0.0221, final regret 0.5089, cost units 1.08. Decision CHANGED versus reference.

#### nyc_taxi-13 record 135 (final_decision_changed)

1. Reference: value 6613.0000, score 0.9867, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6848.7881, score 1.1014.
2. Eq. (2) DSME sensitivity: 0.9378. High sensitivity, a small value change can move this decision.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6848.7881, score 1.1014, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.1146 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5133.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6848.7881, score 1.1014, decision "high demand hour alert", final deviation 0.1146, final regret 0.5133, cost units 1.08. Decision CHANGED versus reference.

#### nyc_taxi-14 record 428 (final_decision_changed)

1. Reference: value 6777.0000, score 1.0665, decision "high demand hour alert" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6613.8559, score 0.9871.
2. Eq. (2) DSME sensitivity: 0.7506. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6613.8559, score 0.9871, decision "normal hour".
6. Eq. (4) DICE: deviation E_D,t 0.0793 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5665.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6613.8559, score 0.9871, decision "normal hour", final deviation 0.0793, final regret 0.5665, cost units 1.08. Decision CHANGED versus reference.

#### nyc_taxi-15 record 662 (final_decision_changed)

1. Reference: value 6449.0000, score 0.9070, decision "normal hour" (threshold score 1.0). Observed pipeline input after injected noise, missing, or delay: value 6825.9577, score 1.0903.
2. Eq. (2) DSME sensitivity: 0.6826. Lower sensitivity, this decision is comparatively robust.
3. Eq. (6) regret budget split across three stages: [0.005106, 0.006383, 0.008511], stage 1 regret limit 0.005106 of total budget 0.02.
4. Eq. (7) AFPE fidelity chosen: full, predicted deviation 0.1200.
5. First processed: value 6825.9577, score 1.0903, decision "high demand hour alert".
6. Eq. (4) DICE: deviation E_D,t 0.1833 versus epsilon 0.20, certificate PASS. Eq. (5) first-pass regret 0.5930.
7. Eq. (8) CRVE: none, certificate passed.
8. Final: value 6825.9577, score 1.0903, decision "high demand hour alert", final deviation 0.1833, final regret 0.5930, cost units 1.08. Decision CHANGED versus reference.

## Yahoo Webscope S5

Not run and not traced, for the access reason stated above. No example
numbers are reported for Yahoo S5.
