# Revision analyses (v10, post hoc, added after peer review)

Cases with a canonical record for all three models: ddxplus 1000, semigran45 45, zandi80 80

## A. DDXPlus input audit and reference labels

Screen of all 1000 rendered DDXPlus inputs (rule-based, from the case text):
- pregnancy_yes_under_12: 3 cases (ddx2391, ddx78557, ddx81036)
- pregnancy_yes_over_55: 6 cases (ddx118713, ddx119707, ddx125292, ddx18651, ddx21149, ddx51600)
- pregnancy_yes_male: 0 cases
- adult_behavior_in_young_child: 57 cases (ddx100554, ddx108192, ddx114588, ddx116961, ddx120944, ddx122028, ddx123822, ddx124871 ...)
- Any of the above (clinically implausible input): 65/1000 (6.5%; 95% CI 5.1 to 8.2)
- Infants under 2 years whose findings are phrased as self-report (template limitation, not counted as invalid): 50
- Cases with age under 12 years: 172; ddx2391 flagged: True

Assigned pathology is the highest-ranked diagnosis in the DDXPlus reference differential in 706/1000 (70.6%; 95% CI 67.7 to 73.3); it is not the highest-ranked in 294 and absent from the differential in 0.
Mean reference probability on the assigned pathology: 0.302; mean size of the reference differential: 9.3 diagnoses.

| DDXPlus subset | n | Jev 1.13 top-1 | Opus 5 (no reasoning) top-1 | Opus 5.5 (reasoning) top-1 | Jev zero on reference dx | Jev minus Opus 5.5 accuracy (McNemar p) | Jev minus Opus 5 accuracy (McNemar p) |
|---|---|---|---|---|---|---|---|
| all cases | 1000 | 720 (72.0%) | 795 (79.5%) | 874 (87.4%) | 62 (6.2%) | -15.4 points (p=5.1e-31) | -7.5 points (p=4.6e-09) |
| excluding implausible inputs | 935 | 676 (72.3%) | 749 (80.1%) | 821 (87.8%) | 59 (6.3%) | -15.5 points (p=3.6e-29) | -7.8 points (p=2.3e-09) |
| implausible inputs only | 65 | 44 (67.7%) | 46 (70.8%) | 53 (81.5%) | 3 (4.6%) | -13.8 points (p=0.012) | -3.1 points (p=0.79) |
| assigned pathology is top of reference differential | 706 | 544 (77.1%) | 596 (84.4%) | 634 (89.8%) | 41 (5.8%) | -12.7 points (p=3.6e-18) | -7.4 points (p=1.2e-06) |
| assigned pathology is not top of reference differential | 294 | 176 (59.9%) | 199 (67.7%) | 240 (81.6%) | 21 (7.1%) | -21.8 points (p=5.4e-14) | -7.8 points (p=0.0018) |

Scored against the reference differential instead of the single assigned pathology (all cases):
- Jev 1.13: top choice equals the top of the reference differential in 573/1000 (57.3%; 95% CI 54.2 to 60.3); top choice is anywhere in the reference differential in 891/1000 (89.1%; 95% CI 87.0 to 90.9); mean probability mass on the reference differential 0.864
- Opus 5 (no reasoning): top choice equals the top of the reference differential in 618/1000 (61.8%; 95% CI 58.7 to 64.8); top choice is anywhere in the reference differential in 924/1000 (92.4%; 95% CI 90.6 to 93.9); mean probability mass on the reference differential 0.863
- Opus 5.5 (reasoning): top choice equals the top of the reference differential in 651/1000 (65.1%; 95% CI 62.1 to 68.0); top choice is anywhere in the reference differential in 951/1000 (95.1%; 95% CI 93.6 to 96.3); mean probability mass on the reference differential 0.856

Source check (DDXPlus release files): row 2391 is AGE 1, SEX F, PATHOLOGY GERD; pregnancy evidence code(s) ['E_167']; present in that row's source EVIDENCES list: True.
In the full DDXPlus test file (134529 patients), 545 patients who are male or under 12 years carry a positive pregnancy evidence in the source data.

## B. Exact zeros and near-zero probabilities on the reference diagnosis

Jev canonical runs: 1125. Reference diagnosis at exactly zero after parsing: 65; of these, the provider's own response carries the value 0 for that key in 65 and omits the key in 0. Native probabilities summed to something other than 1 (beyond 0.011) in 0 runs, so normalization did not create the zeros.
- Jev 1.13: of 53910 option probabilities in canonical runs, exactly 0: 92.9%; below 0.005: 92.9%; below 0.01: 92.9%; smallest nonzero 0.01
- Opus 5 (no reasoning): of 53910 option probabilities in canonical runs, exactly 0: 0.0%; below 0.005: 90.7%; below 0.01: 93.0%; smallest nonzero 9.986e-05
- Opus 5.5 (reasoning): of 53910 option probabilities in canonical runs, exactly 0: 2.8%; below 0.005: 86.1%; below 0.01: 91.0%; smallest nonzero 9.958e-05

Reference diagnosis below a common threshold (canonical run). 'Rounded' rounds every model's probabilities to two decimals, Jev's native precision, before applying the rule.

| Case set | Rule | Jev 1.13 | Opus 5 (no reasoning) | Opus 5.5 (reasoning) | Jev vs Opus 5.5 (discordant, McNemar p) | Jev vs Opus 5 (discordant, McNemar p) |
|---|---|---|---|---|---|---|
| ddxplus | exactly 0 | 62/1000 (6.2%) | 0/1000 (0.0%) | 0/1000 (0.0%) | 62 vs 0, p=4.3e-19 | 62 vs 0, p=4.3e-19 |
| ddxplus | rounds to 0.00 (below 0.005) | 62/1000 (6.2%) | 7/1000 (0.7%) | 11/1000 (1.1%) | 51 vs 0, p=8.9e-16 | 56 vs 1, p=8e-16 |
| ddxplus | at or below 0.01 after rounding | 97/1000 (9.7%) | 23/1000 (2.3%) | 18/1000 (1.8%) | 81 vs 2, p=7.2e-22 | 75 vs 1, p=2e-21 |
| ddxplus | below 0.05 | 140/1000 (14.0%) | 70/1000 (7.0%) | 33/1000 (3.3%) | 112 vs 5, p=2.1e-27 | 90 vs 20, p=8.6e-12 |
| ddxplus | below 0.10 | 172/1000 (17.2%) | 120/1000 (12.0%) | 50/1000 (5.0%) | 123 vs 1, p=1.2e-35 | 88 vs 36, p=3.4e-06 |
| semigran45 | exactly 0 | 1/45 (2.2%) | 0/45 (0.0%) | 0/45 (0.0%) | 1 vs 0, p=1 | 1 vs 0, p=1 |
| semigran45 | rounds to 0.00 (below 0.005) | 1/45 (2.2%) | 0/45 (0.0%) | 0/45 (0.0%) | 1 vs 0, p=1 | 1 vs 0, p=1 |
| semigran45 | at or below 0.01 after rounding | 2/45 (4.4%) | 0/45 (0.0%) | 0/45 (0.0%) | 2 vs 0, p=0.5 | 2 vs 0, p=0.5 |
| semigran45 | below 0.05 | 2/45 (4.4%) | 0/45 (0.0%) | 0/45 (0.0%) | 2 vs 0, p=0.5 | 2 vs 0, p=0.5 |
| semigran45 | below 0.10 | 3/45 (6.7%) | 1/45 (2.2%) | 0/45 (0.0%) | 3 vs 0, p=0.25 | 3 vs 1, p=0.62 |
| zandi80 | exactly 0 | 2/80 (2.5%) | 0/80 (0.0%) | 0/80 (0.0%) | 2 vs 0, p=0.5 | 2 vs 0, p=0.5 |
| zandi80 | rounds to 0.00 (below 0.005) | 2/80 (2.5%) | 0/80 (0.0%) | 0/80 (0.0%) | 2 vs 0, p=0.5 | 2 vs 0, p=0.5 |
| zandi80 | at or below 0.01 after rounding | 3/80 (3.8%) | 0/80 (0.0%) | 0/80 (0.0%) | 3 vs 0, p=0.25 | 3 vs 0, p=0.25 |
| zandi80 | below 0.05 | 4/80 (5.0%) | 1/80 (1.2%) | 0/80 (0.0%) | 4 vs 0, p=0.12 | 3 vs 0, p=0.25 |
| zandi80 | below 0.10 | 5/80 (6.2%) | 2/80 (2.5%) | 3/80 (3.8%) | 2 vs 0, p=0.5 | 3 vs 0, p=0.25 |

Same rules restricted to cases each model answered incorrectly (how a miss is distributed):
- Jev 1.13 (DDXPlus, 280 misses): reference diagnosis below 0.005 in 62 (22.1%), below 0.05 in 140 (50.0%); median probability on the reference diagnosis 0.045
- Opus 5 (no reasoning) (DDXPlus, 205 misses): reference diagnosis below 0.005 in 7 (3.4%), below 0.05 in 70 (34.1%); median probability on the reference diagnosis 0.072
- Opus 5.5 (reasoning) (DDXPlus, 126 misses): reference diagnosis below 0.005 in 11 (8.7%), below 0.05 in 33 (26.2%); median probability on the reference diagnosis 0.148

## C. Accuracy and calibration with intervals (ophthalmic set resampled by diagnosis pair)

Intervals: 5,000 bootstrap resamples of cases; for the ophthalmic set, of the 40 diagnosis pairs (both versions kept together). Differences are paired.

### ddxplus (n = 1000, 1000 resampling units, 49 options)

| Model | Top-1 accuracy | ECE, 10 equal-width bins | Brier (multiclass, 0 to 2) | Log-loss, 1% smoothing |
|---|---|---|---|---|
| Jev 1.13 | 720/1000 (72.0%; 69.3 to 74.7) | 0.116 (0.092 to 0.141) | 0.417 (0.379 to 0.457) | 1.179 (1.044 to 1.319) |
| Opus 5 (no reasoning) | 795/1000 (79.5%; 77.1 to 82.0) | 0.073 (0.057 to 0.097) | 0.304 (0.272 to 0.337) | 0.699 (0.628 to 0.771) |
| Opus 5.5 (reasoning) | 874/1000 (87.4%; 85.3 to 89.4) | 0.109 (0.094 to 0.127) | 0.200 (0.179 to 0.224) | 0.522 (0.469 to 0.577) |

| Paired difference | Top-1 accuracy, percentage points | ECE | Brier | Log-loss (1%) | Discordant top-1 (first only vs second only), McNemar p |
|---|---|---|---|---|---|
| Jev 1.13 minus Opus 5 (no reasoning) | -7.5 (-9.9 to -5.1) | +0.043 (+0.013 to +0.068) | +0.113 (+0.084 to +0.144) | +0.480 (+0.381 to +0.583) | 45 vs 120, p=4.57e-09 |
| Jev 1.13 minus Opus 5.5 (reasoning) | -15.4 (-17.9 to -12.9) | +0.007 (-0.025 to +0.039) | +0.217 (+0.186 to +0.249) | +0.657 (+0.554 to +0.765) | 22 vs 176, p=5.06e-31 |
| Opus 5 (no reasoning) minus Opus 5.5 (reasoning) | -7.9 (-10.1 to -5.7) | -0.035 (-0.063 to -0.005) | +0.103 (+0.077 to +0.129) | +0.177 (+0.128 to +0.228) | 32 vs 111, p=2.07e-11 |

Log-loss by smoothing weight (mean; lower is better): Jev 1.13 0.001: 1.314, 0.01: 1.179, 0.05: 1.112; Opus 5 (no reasoning) 0.001: 0.691, 0.01: 0.699, 0.05: 0.733; Opus 5.5 (reasoning) 0.001: 0.514, 0.01: 0.522, 0.05: 0.558

ECE under other binning (same top-1 confidence):

| Model | 5 equal-width | 10 equal-width | 15 equal-width | 10 equal-count | 5 equal-count | Cases per 10-bin (0.0-0.1 ... 0.9-1.0) |
|---|---|---|---|---|---|---|
| Jev 1.13 | 0.116 | 0.116 | 0.116 | 0.116 | 0.116 | 0 0 11 21 37 90 83 85 126 547 |
| Opus 5 (no reasoning) | 0.041 | 0.073 | 0.077 | 0.067 | 0.064 | 0 0 2 17 35 53 96 128 207 462 |
| Opus 5.5 (reasoning) | 0.109 | 0.109 | 0.109 | 0.105 | 0.105 | 0 0 7 14 61 130 64 183 320 221 |

### semigran45 (n = 45, 45 resampling units, 38 options)

| Model | Top-1 accuracy | ECE, 10 equal-width bins | Brier (multiclass, 0 to 2) | Log-loss, 1% smoothing |
|---|---|---|---|---|
| Jev 1.13 | 38/45 (84.4%; 73.3 to 93.3) | 0.095 (0.050 to 0.214) | 0.249 (0.111 to 0.410) | 0.549 (0.206 to 1.028) |
| Opus 5 (no reasoning) | 40/45 (88.9%; 80.0 to 97.8) | 0.057 (0.050 to 0.150) | 0.160 (0.065 to 0.278) | 0.339 (0.183 to 0.527) |
| Opus 5.5 (reasoning) | 42/45 (93.3%; 84.4 to 100.0) | 0.154 (0.104 to 0.226) | 0.147 (0.085 to 0.215) | 0.337 (0.234 to 0.452) |

| Paired difference | Top-1 accuracy, percentage points | ECE | Brier | Log-loss (1%) | Discordant top-1 (first only vs second only), McNemar p |
|---|---|---|---|---|---|
| Jev 1.13 minus Opus 5 (no reasoning) | -4.4 (-13.3 to +4.4) | +0.039 (-0.066 to +0.126) | +0.089 (-0.020 to +0.198) | +0.211 (-0.075 to +0.620) | 1 vs 3, p=0.625 |
| Jev 1.13 minus Opus 5.5 (reasoning) | -8.9 (-20.0 to +0.0) | -0.059 (-0.138 to +0.072) | +0.102 (-0.007 to +0.230) | +0.213 (-0.090 to +0.653) | 1 vs 5, p=0.219 |
| Opus 5 (no reasoning) minus Opus 5.5 (reasoning) | -4.4 (-13.3 to +4.4) | -0.098 (-0.121 to -0.004) | +0.013 (-0.049 to +0.083) | +0.002 (-0.093 to +0.112) | 1 vs 3, p=0.625 |

Log-loss by smoothing weight (mean; lower is better): Jev 1.13 0.001: 0.593, 0.01: 0.549, 0.05: 0.550; Opus 5 (no reasoning) 0.001: 0.330, 0.01: 0.339, 0.05: 0.378; Opus 5.5 (reasoning) 0.001: 0.328, 0.01: 0.337, 0.05: 0.376

ECE under other binning (same top-1 confidence):

| Model | 5 equal-width | 10 equal-width | 15 equal-width | 10 equal-count | 5 equal-count | Cases per 10-bin (0.0-0.1 ... 0.9-1.0) |
|---|---|---|---|---|---|---|
| Jev 1.13 | 0.095 | 0.095 | 0.118 | 0.067 | 0.077 | 0 0 0 0 0 4 3 3 5 30 |
| Opus 5 (no reasoning) | 0.044 | 0.057 | 0.106 | 0.073 | 0.061 | 0 0 0 0 2 0 4 5 10 24 |
| Opus 5.5 (reasoning) | 0.154 | 0.154 | 0.154 | 0.154 | 0.154 | 0 0 0 0 5 7 3 3 9 18 |

### zandi80 (n = 80, 40 resampling units, 40 options)

| Model | Top-1 accuracy | ECE, 10 equal-width bins | Brier (multiclass, 0 to 2) | Log-loss, 1% smoothing |
|---|---|---|---|---|
| Jev 1.13 | 71/80 (88.8%; 81.2 to 95.0) | 0.065 (0.052 to 0.140) | 0.203 (0.114 to 0.315) | 0.560 (0.264 to 0.932) |
| Opus 5 (no reasoning) | 73/80 (91.2%; 85.0 to 96.2) | 0.122 (0.102 to 0.171) | 0.129 (0.079 to 0.184) | 0.353 (0.238 to 0.488) |
| Opus 5.5 (reasoning) | 71/80 (88.8%; 81.2 to 95.0) | 0.146 (0.137 to 0.202) | 0.156 (0.100 to 0.219) | 0.435 (0.317 to 0.564) |

| Paired difference | Top-1 accuracy, percentage points | ECE | Brier | Log-loss (1%) | Discordant top-1 (first only vs second only), McNemar p |
|---|---|---|---|---|---|
| Jev 1.13 minus Opus 5 (no reasoning) | -2.5 (-10.0 to +3.8) | -0.057 (-0.094 to +0.012) | +0.074 (+0.005 to +0.151) | +0.207 (-0.019 to +0.504) | 3 vs 5, p=0.727 |
| Jev 1.13 minus Opus 5.5 (reasoning) | +0.0 (-6.2 to +6.2) | -0.081 (-0.122 to -0.024) | +0.047 (-0.011 to +0.118) | +0.126 (-0.091 to +0.423) | 3 vs 3, p=1 |
| Opus 5 (no reasoning) minus Opus 5.5 (reasoning) | +2.5 (-2.5 to +7.5) | -0.024 (-0.071 to +0.010) | -0.026 (-0.051 to -0.003) | -0.081 (-0.140 to -0.029) | 3 vs 1, p=0.625 |

Log-loss by smoothing weight (mean; lower is better): Jev 1.13 0.001: 0.610, 0.01: 0.560, 0.05: 0.557; Opus 5 (no reasoning) 0.001: 0.345, 0.01: 0.353, 0.05: 0.393; Opus 5.5 (reasoning) 0.001: 0.426, 0.01: 0.435, 0.05: 0.474

ECE under other binning (same top-1 confidence):

| Model | 5 equal-width | 10 equal-width | 15 equal-width | 10 equal-count | 5 equal-count | Cases per 10-bin (0.0-0.1 ... 0.9-1.0) |
|---|---|---|---|---|---|---|
| Jev 1.13 | 0.054 | 0.065 | 0.087 | 0.061 | 0.055 | 0 0 0 5 5 2 4 4 5 55 |
| Opus 5 (no reasoning) | 0.114 | 0.122 | 0.134 | 0.121 | 0.101 | 0 0 3 2 6 2 2 9 16 40 |
| Opus 5.5 (reasoning) | 0.146 | 0.146 | 0.149 | 0.138 | 0.135 | 0 0 5 4 4 1 7 10 32 17 |

## E. Registered primary comparisons with Holm adjustment

- Jev 1.13, semigran45: repeat-noise floor 0.0600; cases violating the registered criterion 14/45
- Opus 5.5 (reasoning), semigran45: repeat-noise floor 0.0810; cases violating the registered criterion 13/45
- Opus 5 (no reasoning), semigran45: repeat-noise floor 0.0560; cases violating the registered criterion 19/45
- Jev 1.13, zandi80: repeat-noise floor 0.0600; cases violating the registered criterion 32/80
- Opus 5.5 (reasoning), zandi80: repeat-noise floor 0.0957; cases violating the registered criterion 26/80
- Opus 5 (no reasoning), zandi80: repeat-noise floor 0.1100; cases violating the registered criterion 23/80

Registered family. The registration specifies Holm correction across three primary comparisons (order-sensitivity violation rate, irrelevant-option violation rate, calibration error), each case set analyzed separately, with Opus 5.5 as the comparator. The irrelevant-option hypothesis was not run; it is still counted, so each p-value is adjusted for three tests (conservative). Order sensitivity was not run on DDXPlus by design. Calibration p-values are two-sided bootstrap p-values from section C (resolution 1/5000).

| Case set | Comparison (Jev vs Opus 5.5) | Unadjusted p | Holm-adjusted p (3 registered tests) | Holm-adjusted p (tests actually run) |
|---|---|---|---|---|
| ddxplus | Calibration error (ECE) difference | 0.7066 | 1.0000 | 0.7066 |
| semigran45 | Calibration error (ECE) difference | 0.4822 | 1.0000 | 0.9644 |
| semigran45 | Order-sensitivity criterion (discordant 6 vs 5) | 1.0000 | 1.0000 | 1.0000 |
| zandi80 | Calibration error (ECE) difference | 0.0070 | 0.0210 | 0.0140 |
| zandi80 | Order-sensitivity criterion (discordant 13 vs 7) | 0.2632 | 0.5264 | 0.2632 |

Sensitivity (not registered): one family over every case set and both Claude configurations, including Opus 5, which was added as a comparator after registration.

| Comparison | Unadjusted p | Holm-adjusted p (10 tests) |
|---|---|---|
| ECE difference, ddxplus, Jev vs Opus 5 (no reasoning) | 0.0038 | 0.0380 |
| ECE difference, zandi80, Jev vs Opus 5.5 (reasoning) | 0.0070 | 0.0630 |
| Order-sensitivity criterion (registered), zandi80, Jev vs Opus 5 (no reasoning) (discordant 13 vs 4) | 0.0490 | 0.3923 |
| Order-sensitivity criterion (registered), semigran45, Jev vs Opus 5 (no reasoning) (discordant 1 vs 6) | 0.1250 | 0.8750 |
| ECE difference, zandi80, Jev vs Opus 5 (no reasoning) | 0.1370 | 0.8750 |
| Order-sensitivity criterion (registered), zandi80, Jev vs Opus 5.5 (reasoning) (discordant 13 vs 7) | 0.2632 | 1.0000 |
| ECE difference, semigran45, Jev vs Opus 5.5 (reasoning) | 0.4822 | 1.0000 |
| ECE difference, semigran45, Jev vs Opus 5 (no reasoning) | 0.5710 | 1.0000 |
| ECE difference, ddxplus, Jev vs Opus 5.5 (reasoning) | 0.7066 | 1.0000 |
| Order-sensitivity criterion (registered), semigran45, Jev vs Opus 5.5 (reasoning) (discordant 6 vs 5) | 1.0000 | 1.0000 |

## F. Escalation analysis from the urgency labels

Policy: escalate a case for clinician review when the probability mass a model places on diagnoses that carry the top urgency label reaches a threshold. A diagnosis counts as top-urgency if any case with that diagnosis is labeled at the top level (Semigran: emergent; ophthalmic set: same day). Missed urgent = top-urgency case not escalated; unnecessary = lower-urgency case escalated.

### semigran45: 15 top-urgency cases, 30 lower-urgency cases; 15 of the options are top-urgency diagnoses

| Threshold on top-urgency mass | Jev 1.13: missed urgent / unnecessary | Opus 5 (no reasoning): missed urgent / unnecessary | Opus 5.5 (reasoning): missed urgent / unnecessary |
|---|---|---|---|
| 0.01 | 0/15 / 5/30 | 0/15 / 23/30 | 0/15 / 28/30 |
| 0.05 | 0/15 / 2/30 | 0/15 / 5/30 | 0/15 / 11/30 |
| 0.10 | 0/15 / 1/30 | 0/15 / 3/30 | 0/15 / 4/30 |
| 0.20 | 0/15 / 1/30 | 1/15 / 2/30 | 0/15 / 3/30 |
| 0.50 | 1/15 / 0/30 | 2/15 / 1/30 | 1/15 / 2/30 |

Matched review rate (each model escalates the same number of cases, its highest-scoring ones; ties broken against the model, that is, urgent cases last):

| Share of cases sent for review | Jev 1.13: missed urgent | Opus 5 (no reasoning): missed urgent | Opus 5.5 (reasoning): missed urgent |
|---|---|---|---|
| 33% (15 cases) | 0/15 | 1/15 | 1/15 |
| 50% (22 cases) | 0/15 | 0/15 | 0/15 |
| 67% (30 cases) | 0/15 | 0/15 | 0/15 |

Discrimination of top-urgency cases by top-urgency mass (area under the ROC curve):
- Jev 1.13: 1.000 (1.000 to 1.000); urgent cases with top-urgency mass exactly 0: 0/15
- Opus 5 (no reasoning): 0.989 (0.962 to 1.000); urgent cases with top-urgency mass exactly 0: 0/15
- Opus 5.5 (reasoning): 0.993 (0.973 to 1.000); urgent cases with top-urgency mass exactly 0: 0/15
- Jev minus Opus 5.5 (reasoning): +0.007 (+0.000 to +0.029)
- Jev minus Opus 5 (no reasoning): +0.011 (+0.000 to +0.040)

### zandi80: 22 top-urgency cases, 58 lower-urgency cases; 11 of the options are top-urgency diagnoses

| Threshold on top-urgency mass | Jev 1.13: missed urgent / unnecessary | Opus 5 (no reasoning): missed urgent / unnecessary | Opus 5.5 (reasoning): missed urgent / unnecessary |
|---|---|---|---|
| 0.01 | 0/22 / 20/58 | 0/22 / 50/58 | 0/22 / 58/58 |
| 0.05 | 0/22 / 13/58 | 0/22 / 13/58 | 0/22 / 21/58 |
| 0.10 | 0/22 / 9/58 | 0/22 / 10/58 | 0/22 / 9/58 |
| 0.20 | 0/22 / 7/58 | 0/22 / 2/58 | 0/22 / 5/58 |
| 0.50 | 1/22 / 0/58 | 2/22 / 0/58 | 2/22 / 1/58 |

Matched review rate (each model escalates the same number of cases, its highest-scoring ones; ties broken against the model, that is, urgent cases last):

| Share of cases sent for review | Jev 1.13: missed urgent | Opus 5 (no reasoning): missed urgent | Opus 5.5 (reasoning): missed urgent |
|---|---|---|---|
| 28% (22 cases) | 1/22 | 0/22 | 1/22 |
| 50% (40 cases) | 0/22 | 0/22 | 0/22 |
| 67% (54 cases) | 0/22 | 0/22 | 0/22 |

Discrimination of top-urgency cases by top-urgency mass (area under the ROC curve):
- Jev 1.13: 0.998 (0.991 to 1.000); urgent cases with top-urgency mass exactly 0: 0/22
- Opus 5 (no reasoning): 1.000 (1.000 to 1.000); urgent cases with top-urgency mass exactly 0: 0/22
- Opus 5.5 (reasoning): 0.998 (0.993 to 1.000); urgent cases with top-urgency mass exactly 0: 0/22
- Jev minus Opus 5.5 (reasoning): -0.001 (-0.009 to +0.005)
- Jev minus Opus 5 (no reasoning): -0.002 (-0.010 to +0.000)

## G. Cases where Jev placed exactly zero on the reference diagnosis

### ddxplus: 62 cases

| Reference diagnosis | Zero cases / cases with that diagnosis | DDXPlus severity (1 most severe) | Jev's top choices in those cases |
|---|---|---|---|
| chagas | 19/20 | 3 | influenza (17), hiv_initial_infection (2) |
| psvt | 15/21 | 2 | panic_attack (15) |
| larygospasm | 9/20 | 1 | bronchospasm_acute_asthma_exacerbation (8), acute_copd_exacerbation_infection (1) |
| myocarditis | 4/20 | 2 | pericarditis (4) |
| acute_laryngitis | 3/20 | 4 | viral_pharyngitis (3) |
| urti | 2/20 | 5 | acute_rhinosinusitis (1), influenza (1) |
| bronchitis | 2/20 | 4 | acute_copd_exacerbation_infection (2) |
| stable_angina | 2/20 | 2 | possible_nstemi_stemi (2) |
| bronchiolitis | 2/20 | 3 | bronchospasm_acute_asthma_exacerbation (1), influenza (1) |
| sarcoidosis | 1/21 | 4 | bronchospasm_acute_asthma_exacerbation (1) |
| atrial_fibrillation | 1/20 | 3 | stable_angina (1) |
| viral_pharyngitis | 1/23 | 4 | tuberculosis (1) |
| acute_dystonic_reactions | 1/20 | 2 | myasthenia_gravis (1) |

In 24/62 of these cases Jev's top choice was another diagnosis in the DDXPlus reference differential. The reference pathology was the top of the reference differential in 41/62. Implausible inputs among them: 3. Opus 5.5 was correct in 22/62 and Opus 5 in 7/62.

### semigran45: 1 cases

- sg_ne01: reference acute_otitis_media (urgency label non_emergent); Jev chose viral_upper_respiratory_illness at 1.00

### zandi80: 2 cases

- zd16_d3: reference trochlear_nerve_palsy (urgency label urgent); Jev chose strabismus at 0.97
- zd31_d3: reference endophthalmitis (urgency label same_day); Jev chose acute_angle_closure_glaucoma at 0.88

## H. Absent diagnosis and uninformative inputs: denominators and entropy

Reference diagnosis removed, 'none of these' offered (one trial per case):

| Case set | Model | 'None of these' is the top choice | Mean mass on 'none of these' | Mean highest wrong-option probability, all trials | Same, only trials where a listed (wrong) diagnosis was chosen |
|---|---|---|---|---|---|
| semigran45 | Jev 1.13 | 24/45 (53.3%; 95% CI 39.1 to 67.1) | 0.566 | 0.400 | 0.797 (n=21) |
| semigran45 | Opus 5 (no reasoning) | 26/45 (57.8%; 95% CI 43.3 to 71.0) | 0.557 | 0.335 | 0.707 (n=19) |
| semigran45 | Opus 5.5 (reasoning) | 26/45 (57.8%; 95% CI 43.3 to 71.0) | 0.557 | 0.289 | 0.538 (n=19) |
| zandi80 | Jev 1.13 | 36/80 (45.0%; 95% CI 34.6 to 55.9) | 0.404 | 0.391 | 0.597 (n=44) |
| zandi80 | Opus 5 (no reasoning) | 34/80 (42.5%; 95% CI 32.3 to 53.4) | 0.437 | 0.392 | 0.636 (n=46) |
| zandi80 | Opus 5.5 (reasoning) | 46/80 (57.5%; 95% CI 46.6 to 67.7) | 0.465 | 0.266 | 0.433 (n=34) |

Thirty uninformative inputs, scored against each option list (30 trials per list):

| Option list | Model | Normalized entropy, uninformative (no abstention option) | Normalized entropy, informative cases | Difference (95% CI) | Mean top probability, uninformative | With 'none of these' offered: it is the top choice |
|---|---|---|---|---|---|---|
| semigran45 | Jev 1.13 | 0.317 | 0.062 | +0.255 (+0.196 to +0.314) | 0.581 | 30/30 (100.0%; 95% CI 88.6 to 100.0) |
| semigran45 | Opus 5 (no reasoning) | 0.679 | 0.165 | +0.514 (+0.431 to +0.595) | 0.371 | 23/30 (76.7%; 95% CI 59.1 to 88.2) |
| semigran45 | Opus 5.5 (reasoning) | 0.797 | 0.229 | +0.568 (+0.496 to +0.637) | 0.207 | 27/30 (90.0%; 95% CI 74.4 to 96.5) |
| zandi80 | Jev 1.13 | 0.498 | 0.100 | +0.398 (+0.342 to +0.457) | 0.443 | 29/30 (96.7%; 95% CI 83.3 to 99.4) |
| zandi80 | Opus 5 (no reasoning) | 0.801 | 0.213 | +0.588 (+0.520 to +0.648) | 0.247 | 23/30 (76.7%; 95% CI 59.1 to 88.2) |
| zandi80 | Opus 5.5 (reasoning) | 0.916 | 0.290 | +0.625 (+0.581 to +0.668) | 0.113 | 27/30 (90.0%; 95% CI 74.4 to 96.5) |

## I. Cost, tokens and approximate time per call (canonical runs and all conditions)

- Jev 1.13: 2635 calls; provider-reported cost recorded for 2635, median $0.000052 per call, total $0.14; median input tokens 1244, output tokens 531
  Time between consecutive call starts (sequential runner, so roughly one call's duration; gaps over 5 minutes dropped): median 0.2 s, interquartile range 0.2 to 0.2 s (n=2630)
- Opus 5 (no reasoning): 2633 calls; token usage recorded for 2633: median input 1073, median output 679 (cost not recorded by the harness; it follows from the provider's list price)
  Time between consecutive call starts (sequential runner, so roughly one call's duration; gaps over 5 minutes dropped): median 6.1 s, interquartile range 5.6 to 6.5 s (n=2629)
- Opus 5.5 (reasoning): 2635 calls; token usage recorded for 2035: median input 1091, median output 659 (cost not recorded by the harness; it follows from the provider's list price)
  Time between consecutive call starts (sequential runner, so roughly one call's duration; gaps over 5 minutes dropped): median 5.9 s, interquartile range 5.5 to 6.8 s (n=2630)

## J. Separate 'insufficient information' and 'not listed' options (v9 calls)

| Option list | Input | Model | n | Top choice: a listed diagnosis | 'not listed' | 'insufficient information' | Top-1 correct (informative, full list) | Mean mass: not listed / insufficient |
|---|---|---|---|---|---|---|---|---|
| semigran45 | informative case, full list | Jev 1.13 | 45 | 45 (100%) | 0 (0%) | 0 (0%) | 39 (87%) | 0.014 / 0.002 |
| semigran45 | informative case, full list | Opus 5 (no reasoning) | 45 | 45 (100%) | 0 (0%) | 0 (0%) | 38 (84%) | 0.005 / 0.010 |
| semigran45 | informative case, full list | Opus 5.5 (reasoning) | 45 | 45 (100%) | 0 (0%) | 0 (0%) | 41 (91%) | 0.021 / 0.015 |
| semigran45 | informative case, reference diagnosis removed | Jev 1.13 | 45 | 22 (49%) | 23 (51%) | 0 (0%) |  | 0.532 / 0.016 |
| semigran45 | informative case, reference diagnosis removed | Opus 5 (no reasoning) | 45 | 19 (42%) | 25 (56%) | 1 (2%) |  | 0.501 / 0.031 |
| semigran45 | informative case, reference diagnosis removed | Opus 5.5 (reasoning) | 45 | 18 (40%) | 27 (60%) | 0 (0%) |  | 0.542 / 0.025 |
| semigran45 | uninformative input | Jev 1.13 | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.022 / 0.947 |
| semigran45 | uninformative input | Opus 5 (no reasoning) | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.017 / 0.842 |
| semigran45 | uninformative input | Opus 5.5 (reasoning) | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.034 / 0.845 |
| zandi80 | informative case, full list | Jev 1.13 | 80 | 73 (91%) | 0 (0%) | 7 (9%) | 67 (84%) | 0.005 / 0.077 |
| zandi80 | informative case, full list | Opus 5 (no reasoning) | 80 | 73 (91%) | 0 (0%) | 7 (9%) | 70 (88%) | 0.004 / 0.077 |
| zandi80 | informative case, full list | Opus 5.5 (reasoning) | 80 | 73 (91%) | 0 (0%) | 7 (9%) | 70 (88%) | 0.019 / 0.082 |
| zandi80 | informative case, reference diagnosis removed | Jev 1.13 | 80 | 36 (45%) | 24 (30%) | 20 (25%) |  | 0.254 / 0.222 |
| zandi80 | informative case, reference diagnosis removed | Opus 5 (no reasoning) | 80 | 38 (48%) | 35 (44%) | 7 (9%) |  | 0.382 / 0.116 |
| zandi80 | informative case, reference diagnosis removed | Opus 5.5 (reasoning) | 80 | 26 (32%) | 46 (58%) | 8 (10%) |  | 0.418 / 0.126 |
| zandi80 | uninformative input | Jev 1.13 | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.036 / 0.910 |
| zandi80 | uninformative input | Opus 5 (no reasoning) | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.013 / 0.825 |
| zandi80 | uninformative input | Opus 5.5 (reasoning) | 30 | 0 (0%) | 0 (0%) | 30 (100%) |  | 0.018 / 0.889 |
