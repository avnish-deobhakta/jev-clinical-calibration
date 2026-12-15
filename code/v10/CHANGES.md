# v10 changes (2026-12-15)

Analysis only; no model calls. Holds only revision_analysis.py; run_v9.py stays in code/v9/ and clients.py in code/v5/.

- Correction to section E of the v9 revision analysis. v9 applied Holm's method to one family of ten tests (every case set, Jev against both Claude configurations). The registration specifies three primary comparisons (order-sensitivity violation rate, irrelevant-option violation rate, calibration error), each case set analyzed separately, against the registered comparator (Opus 5.5). v10 reports that registered family as primary, counting the unrun irrelevant-option test (conservative), and keeps the ten-test family as a labeled sensitivity analysis. No other section changed.
