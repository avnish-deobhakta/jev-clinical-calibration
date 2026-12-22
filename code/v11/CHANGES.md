# v11 (2026-12-22): figure and appendix scripts for the revised manuscript

No model calls. No change to any earlier version folder, to results.jsonl.gz, or to results_v9.jsonl.gz.
No reported number changes.

- `figure1_calibration.py`: draws Figure 1 of the manuscript (calibration of each model's top-1 answer)
  with a Wilson 95% interval for every bin, and writes the bin table. Bins are assigned by the same rule
  as the calibration error in `code/current/analyze.py` (`min(int(confidence * 10), 9)`).
  `code/current/plots.py` used `numpy.digitize` on floating-point edges, which put some values lying
  exactly on a bin edge in the lower bin, so a few low-count points in `results/figures/` differ from the
  new figure. The reported ECE values never depended on `plots.py` and are unchanged.
- `appendix_tables.py`: writes the tables for Multimedia Appendices 2 and 3: how often a response had to be
  rescaled, carried a key that is not on the option list, or omitted a listed key; and the 65 DDXPlus cases
  flagged by the rule-based screen with the finding that triggered each flag. The screening rules are copied
  unchanged from `code/v10/revision_analysis.py`, section A.

Outputs are in `results/figures_v11/` and `results/appendix_v11/`.

Notes recorded with this version:
- The screen is deliberately broad. Six of the 57 "adult behavior in a young child" flags come from the
  DDXPlus question "Do you attend or work in a daycare", which is plausible for a child. All 65 flagged
  cases were excluded in the sensitivity analysis; the manuscript states this.
- Opus 5 (reasoning off) added a key of its own (most often "other") in 41 of 123 responses when the
  reference diagnosis was removed and no "none of these" option was offered, and in 21 of 60 forced-choice
  responses to uninformative inputs. Values on such keys were discarded and the listed options rescaled,
  as for every model. No result in the manuscript comes from the first of these conditions.
