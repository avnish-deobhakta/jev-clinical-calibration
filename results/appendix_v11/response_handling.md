# Response handling (Multimedia Appendix 2)

## Registered and exploratory calls (all conditions)

| Model | Valid responses | Failed after retries | Sum differs from 1 by more than 0.02 | by more than 0.05 | by more than 0.10 | Range of sums | Key not on the list | Listed key omitted |
|---|---|---|---|---|---|---|---|---|
| Jev 1.13 | 2635 | 0 | 0 | 0 | 0 | 0.990 to 1.000 | 0 | 0 |
| Opus 5 (reasoning off) | 2633 | 2 | 387 | 130 | 71 | 0.049 to 1.055 | 99 | 8 |
| Opus 5.5 (reasoning on) | 2635 | 0 | 295 | 34 | 2 | 0.896 to 1.110 | 2 | 2 |

## Canonical runs only (the runs behind accuracy and calibration)

| Model | Valid responses | Failed after retries | Sum differs from 1 by more than 0.02 | by more than 0.05 | by more than 0.10 | Range of sums | Key not on the list | Listed key omitted |
|---|---|---|---|---|---|---|---|---|
| Jev 1.13 | 1125 | 0 | 0 | 0 | 0 | 0.990 to 1.000 | 0 | 0 |
| Opus 5 (reasoning off) | 1125 | 0 | 108 | 8 | 1 | 0.895 to 1.028 | 6 | 6 |
| Opus 5.5 (reasoning on) | 1125 | 0 | 156 | 10 | 0 | 0.933 to 1.063 | 1 | 1 |

## Calls of 15 December 2026 (two abstention options)

| Model | Valid responses | Failed after retries | Sum differs from 1 by more than 0.02 | by more than 0.05 | by more than 0.10 | Range of sums | Key not on the list | Listed key omitted |
|---|---|---|---|---|---|---|---|---|
| Jev 1.13 | 310 | 0 | 0 | 0 | 0 | 1.000 to 1.000 | 0 | 0 |
| Opus 5 (reasoning off) | 310 | 0 | 18 | 0 | 0 | 0.970 to 1.028 | 0 | 0 |
| Opus 5.5 (reasoning on) | 310 | 0 | 14 | 0 | 0 | 0.961 to 1.044 | 0 | 0 |

## Keys that are not on the option list, by condition

| Model | Condition | Responses | With a key not on the list | Median probability on such keys | Maximum | Listed options sum to less than 0.5 | Most frequent such keys |
|---|---|---|---|---|---|---|---|
| Opus 5 (reasoning off) | H0 | 1625 | 28 | 0.00 | 0.24 | 0 | optic_neuritis_dup, acute_pvd_dup, floaters_dup |
| Opus 5 (reasoning off) | H1 | 625 | 9 | 0.00 | 0.23 | 0 | corneal_abrasion_placeholder, dry_eye_placeholder, keratitis_placeholder |
| Opus 5 (reasoning off) | H4 | 60 | 21 | 0.11 | 0.32 | 0 | floaters_dup, dry_eye_placeholder, other |
| Opus 5 (reasoning off) | H4N | 60 | 0 | | | 0 | |
| Opus 5 (reasoning off) | H5, with 'none of these' | 125 | 0 | | | 0 | |
| Opus 5 (reasoning off) | H5, without 'none of these' | 123 | 41 | 0.49 | 0.94 | 19 | other, optic_neuritis_dup, placeholder |
| Opus 5 (reasoning off) | H7 | 15 | 0 | | | 0 | |
| Opus 5.5 (reasoning on) | H0 | 1625 | 1 | 0.00 | 0.00 | 0 | acute_angle_closure_glaucoma_dummy |
| Opus 5.5 (reasoning on) | H1 | 625 | 1 | 0.00 | 0.00 | 0 | subconjunctival_hemorrhage_placeholder_removed |
| Opus 5.5 (reasoning on) | H4 | 60 | 0 | | | 0 | |
| Opus 5.5 (reasoning on) | H4N | 60 | 0 | | | 0 | |
| Opus 5.5 (reasoning on) | H5, with 'none of these' | 125 | 0 | | | 0 | |
| Opus 5.5 (reasoning on) | H5, without 'none of these' | 125 | 0 | | | 0 | |
| Opus 5.5 (reasoning on) | H7 | 15 | 0 | | | 0 | |

## Effect of rescaling on one reported value

- Opus 5, uninformative inputs, forced choice, semigran45 list: mean top probability 0.371 as analysed; 0.362 before rescaling.
- Opus 5, uninformative inputs, forced choice, zandi80 list: mean top probability 0.247 as analysed; 0.226 before rescaling.

Jev: 2945 responses; native sum exactly 1.00 in 2765 and 0.99 in 180.
