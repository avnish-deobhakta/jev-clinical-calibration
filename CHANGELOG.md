# jev_bench changelog

Layout: notebooks/ holds one notebook per version; code/<version>/ holds that version's harness, never edited after creation (a change means a new version folder). Each notebook verifies its code folder against SHA-256 hashes before running. data/ holds study data (hashed, never committed). runs/ holds the latest manifest, notebook snapshot and summary. versions/ holds timestamped manifest copies. The folder is also a git repository, committed by the notebook at setup, before each run and after analysis.

## v3 (2026-09-26)
- Harness code and notebook stored directly in Drive by Claude; no local download or upload needed.
- Notebook loads code/v3/ and refuses to run on any hash mismatch.
- Snapshots write to runs/ and versions/; git history covers the whole folder.
- Harness code identical to v2.

## v2 (2026-09-26, delivered as a download; not run)
- Amendment 1: smoothed NLL (1% uniform mix) primary, raw NLL alongside; output resolution and exact-zero rate reported per model.
- Result rows record harness commit and provider-resolved model version.
- Data sections skip cleanly when files are missing.

## v1 (2026-09-26)
- Initial harness. Pilot confirmed the Jev response format (typesafe/jev-1.13-20260917) and Opus verbalized parsing on one toy case.

## v10 (2026-12-15)
- Analysis only. Holm family in the revision analysis corrected to the registered one (three primary comparisons, per case set, against Opus 5.5); the ten-test family of v9 kept as a sensitivity analysis.

## v9 (2026-12-15)
- Post hoc, after peer review (JMIR Medical Informatics ms#114042). revision_analysis.py: reanalysis of the stored results. run_v9.py: 310 new calls per model offering "none of the listed diagnoses" and "not enough information" as separate options (results_v9.jsonl); the registered results.jsonl is unchanged.

## v11 (2026-12-22)

Figure 1 with 95% intervals and the tables for Multimedia Appendices 2 and 3 (`code/v11/`, `results/figures_v11/`, `results/appendix_v11/`). The verification notebook `notebooks/jev_verify_v2.ipynb` is added. No model calls and no change to any reported number. See `code/v11/CHANGES.md`.
