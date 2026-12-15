"""v10 (December 2026; v9 with the Holm family corrected to the registered one): revision analyses for JMIR Medical Informatics ms#114042.

Analysis only; no model calls. Reads the stored results and case files and writes
revision_summary.md and revision_summary.json. Every analysis here was added after
peer review and is labeled post hoc in the manuscript.

Usage:
  python revision_analysis.py --results results.jsonl[.gz] --data DATA_DIR --out OUT_DIR
      [--extra extra_results.jsonl]   (v9 abstention records, optional)
      [--ddx-raw-dir DIR]             (DDXPlus release files, optional: source check + severity)

Sections
  A  DDXPlus input audit and reference-label analysis (Reviewer CG 1, editor point 1)
  B  Exact zeros and near-zero thresholds at matched precision (CZ 2, 3; CG 3; editor point 2)
  C  Accuracy and calibration with intervals; ophthalmic set clustered by diagnosis pair (CZ 4, 5; CG 4)
  D  ECE bin counts and alternative binning (CZ 6)
  E  Log-loss, smoothing sensitivity, Holm-adjusted primary family (CZ 7, 17; CG 6)
  F  Escalation (triage) analysis from urgency labels (CZ 10; CG 2; editor point 3)
  G  Cases with zero probability on the reference diagnosis (CZ 13)
  H  Absent-diagnosis and uninformative-input denominators, entropy (CZ 11, 19; CG 5, minor 2)
  I  Cost, tokens and approximate time per call (CZ 15; CG minor 1)
  J  Insufficient-information option (v9 records, if supplied) (CZ 11; CG 5)
"""
import argparse
import ast
import csv
import gzip
import itertools
import json
import math
import os
import re
from collections import Counter, defaultdict

import numpy as np
from scipy import stats

SEED = 20261215
B = 5000
NOTA, INSUF = "none_of_these", "insufficient_information"
MODELS = ["jev", "opus5_nothink", "opus_verbalized"]
LABEL = {"jev": "Jev 1.13", "opus5_nothink": "Opus 5 (no reasoning)", "opus_verbalized": "Opus 5.5 (reasoning)"}
DATASETS = ["ddxplus", "semigran45", "zandi80"]
OUT, J = [], {}


def say(s=""):
    OUT.append(s)
    print(s)


def top1(p):
    return max(sorted(p), key=p.get)


def ranked(p):
    return sorted(sorted(p), key=p.get, reverse=True)


def wilson(k, n):
    if n == 0:
        return (float("nan"),) * 3
    z = 1.96
    ph = k / n
    d = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / d
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return ph, max(c - h, 0.0), min(c + h, 1.0)


def pct(k, n):
    p, lo, hi = wilson(k, n)
    return f"{k}/{n} ({100*p:.1f}%; 95% CI {100*lo:.1f} to {100*hi:.1f})"


def mcnemar(b, c):
    return float(stats.binomtest(b, b + c, 0.5).pvalue) if b + c else float("nan")


def ece_of(conf, correct, bins=10, mass=False):
    conf, correct = np.asarray(conf, float), np.asarray(correct, float)
    if len(conf) == 0:
        return float("nan")
    if mass:
        order = np.argsort(conf, kind="stable")
        groups = np.array_split(order, bins)
    else:
        b = np.minimum((conf * bins).astype(int), bins - 1)
        groups = [np.where(b == i)[0] for i in range(bins)]
    return float(sum(abs(conf[g].mean() - correct[g].mean()) * len(g) / len(conf) for g in groups if len(g)))


def norm_entropy(p):
    v = np.array([x for x in p.values() if x > 0])
    return float(-(v * np.log(v)).sum() / math.log(len(p))) if len(p) > 1 else 0.0


def holm(ps):
    order = np.argsort(ps)
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def load(path):
    op = gzip.open if path.endswith(".gz") else open
    with op(path, "rt") as f:
        return [json.loads(l) for l in f if l.strip()]


def cluster_boot(clusters, stat, rng, b=B):
    """clusters: list of index arrays; stat: fn(index array) -> float. Percentile interval."""
    n = len(clusters)
    vals = np.empty(b)
    for i in range(b):
        pick = rng.integers(0, n, n)
        vals[i] = stat(np.concatenate([clusters[j] for j in pick]))
    return float(np.nanpercentile(vals, 2.5)), float(np.nanpercentile(vals, 97.5)), vals


def boot_p(vals):
    """Two-sided bootstrap p for difference = 0."""
    vals = vals[~np.isnan(vals)]
    return float(min(1.0, 2 * min((vals <= 0).mean(), (vals >= 0).mean()) + 1 / len(vals)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--extra")
    ap.add_argument("--ddx-raw-dir")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(SEED)
    recs = [r for r in load(a.results) if not r.get("error") and r["model"] in MODELS]

    # canonical run: H0 repeat 0, first successful record per (model, dataset, case)
    canon = {}
    for r in recs:
        if r["condition"] == "H0" and r["meta"].get("rep") == 0:
            canon.setdefault((r["model"], r["dataset"], r["case_id"]), r)
    ddx = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(a.data, "ddxplus_cases.csv")))}
    sg_path = os.path.join(a.data, "semigran_case_index.csv")
    if not os.path.exists(sg_path):  # the private working folder holds the full case file instead
        sg_path = os.path.join(a.data, "cases.csv")
    sg = {r["case_id"]: r for r in csv.DictReader(open(sg_path, newline="")) if r.get("dataset", "semigran45") == "semigran45"}
    zd = {r["case_id"]: r for r in csv.DictReader(open(os.path.join(a.data, "zandi_cases.csv")))}
    cases = {"ddxplus": ddx, "semigran45": sg, "zandi80": zd}
    ids = {ds: sorted(c for c in cases[ds] if all((m, ds, c) in canon for m in MODELS)) for ds in DATASETS}
    say("# Revision analyses (v10, post hoc, added after peer review)")
    say()
    say("Cases with a canonical record for all three models: " + ", ".join(f"{ds} {len(ids[ds])}" for ds in DATASETS))

    def P(m, ds, c):
        return canon[(m, ds, c)]["probs"]

    def truth(ds, c):
        return cases[ds][c]["true_dx"]

    def clusters_for(ds, idlist):
        if ds == "zandi80":
            g = defaultdict(list)
            for i, c in enumerate(idlist):
                g[zd[c]["pair_id"]].append(i)
            return [np.array(v) for v in g.values()]
        return [np.array([i]) for i in range(len(idlist))]

    def vecs(m, ds, idlist):
        conf, cor, br, pt = [], [], [], []
        for c in idlist:
            p, t = P(m, ds, c), truth(ds, c)
            k = top1(p)
            conf.append(p[k]); cor.append(k == t); pt.append(p.get(t, 0.0))
            br.append(sum((v - (kk == t)) ** 2 for kk, v in p.items()))
        return np.array(conf), np.array(cor, float), np.array(br), np.array(pt)

    # ------------------------------------------------------------------ A
    say("\n## A. DDXPlus input audit and reference labels\n")
    age_re = re.compile(r"^(\d+)-year-old (male|female)")
    flags = defaultdict(list)
    PREG = "Do you think you are pregnant or are you currently pregnant"
    adult_only = {"smoke cigarettes": 10, "drink alcohol excessively": 10, "drink coffee or tea": 5,
                  "intravenous drug": 10, "sexual": 12, "sexually": 12, "menopause": 30,
                  "work in": 12, "worked in": 12, "do you work": 12, "construction": 12,
                  "agriculture": 12, "mining": 12, "pregnan": 12}
    for cid, r in ddx.items():
        m = age_re.match(r["text"])
        age, sex = int(m.group(1)), m.group(2)
        r["_age"], r["_sex"] = age, sex
        sentences = [s.strip() for s in r["text"].split(". ")]
        yes = [s[len("Answers yes to: "):] for s in sentences if s.startswith("Answers yes to: ")]
        if any(PREG in y for y in yes):
            if sex == "male":
                flags["pregnancy_yes_male"].append(cid)
            elif age < 12:
                flags["pregnancy_yes_under_12"].append(cid)
            elif age > 55:
                flags["pregnancy_yes_over_55"].append(cid)
        for kw, minage in adult_only.items():
            if kw == "pregnan":
                continue
            if age < minage and any(kw in y.lower() for y in yes):
                flags["adult_behavior_in_young_child"].append(cid)
                break
        if age < 2 and any(y.lower().startswith(("do you have pain", "do you feel", "have you")) for y in yes):
            flags["infant_self_report_phrasing"].append(cid)
    hard = sorted(set(flags["pregnancy_yes_male"]) | set(flags["pregnancy_yes_under_12"])
                  | set(flags["pregnancy_yes_over_55"]) | set(flags["adult_behavior_in_young_child"]))
    J["A_flags"] = {k: sorted(v) for k, v in flags.items()}
    n = len(ddx)
    say(f"Screen of all {n} rendered DDXPlus inputs (rule-based, from the case text):")
    for k in ["pregnancy_yes_under_12", "pregnancy_yes_over_55", "pregnancy_yes_male", "adult_behavior_in_young_child"]:
        say(f"- {k}: {len(set(flags[k]))} cases" + (f" ({', '.join(sorted(set(flags[k]))[:8])}{' ...' if len(set(flags[k]))>8 else ''})" if flags[k] else ""))
    say(f"- Any of the above (clinically implausible input): {pct(len(hard), n)}")
    say(f"- Infants under 2 years whose findings are phrased as self-report (template limitation, not counted as invalid): {len(set(flags['infant_self_report_phrasing']))}")
    say(f"- Cases with age under 12 years: {sum(1 for r in ddx.values() if r['_age'] < 12)}; ddx2391 flagged: {'ddx2391' in hard}")

    # reference differential
    ref = {c: json.loads(r["reference_differential"]) for c, r in ddx.items()}
    L = ids["ddxplus"]
    top_ref = {c: top1(ref[c]) for c in L}
    rank_ref = {c: (ranked(ref[c]).index(truth("ddxplus", c)) + 1 if truth("ddxplus", c) in ref[c] else None) for c in L}
    not_top = [c for c in L if top_ref[c] != truth("ddxplus", c)]
    absent = [c for c in L if rank_ref[c] is None]
    say(f"\nAssigned pathology is the highest-ranked diagnosis in the DDXPlus reference differential in {pct(len(L)-len(not_top), len(L))}; "
        f"it is not the highest-ranked in {len(not_top)} and absent from the differential in {len(absent)}.")
    say(f"Mean reference probability on the assigned pathology: {np.mean([ref[c].get(truth('ddxplus', c), 0) for c in L]):.3f}; "
        f"mean size of the reference differential: {np.mean([len(ref[c]) for c in L]):.1f} diagnoses.")
    subsets = {"all cases": L, "excluding implausible inputs": [c for c in L if c not in hard],
               "implausible inputs only": [c for c in L if c in hard],
               "assigned pathology is top of reference differential": [c for c in L if c not in not_top],
               "assigned pathology is not top of reference differential": not_top}
    say("\n| DDXPlus subset | n | " + " | ".join(f"{LABEL[m]} top-1" for m in MODELS) + " | Jev zero on reference dx | Jev minus Opus 5.5 accuracy (McNemar p) | Jev minus Opus 5 accuracy (McNemar p) |")
    say("|---|---|---|---|---|---|---|---|")
    J["A_subsets"] = {}
    for name, S in subsets.items():
        if not S:
            continue
        acc = {m: np.array([top1(P(m, "ddxplus", c)) == truth("ddxplus", c) for c in S]) for m in MODELS}
        z = sum(P("jev", "ddxplus", c).get(truth("ddxplus", c), 0) == 0 for c in S)
        cells = []
        for o in ["opus_verbalized", "opus5_nothink"]:
            bb, cc = int((acc["jev"] & ~acc[o]).sum()), int((~acc["jev"] & acc[o]).sum())
            cells.append(f"{100*(acc['jev'].mean()-acc[o].mean()):+.1f} points (p={mcnemar(bb, cc):.2g})")
        say(f"| {name} | {len(S)} | " + " | ".join(f"{int(acc[m].sum())} ({100*acc[m].mean():.1f}%)" for m in MODELS)
            + f" | {z} ({100*z/len(S):.1f}%) | {cells[0]} | {cells[1]} |")
        J["A_subsets"][name] = {"n": len(S), **{m: float(acc[m].mean()) for m in MODELS}, "jev_zero": int(z)}
    say("\nScored against the reference differential instead of the single assigned pathology (all cases):")
    for m in MODELS:
        t1 = [top1(P(m, "ddxplus", c)) for c in L]
        a_top = sum(t == top_ref[c] for t, c in zip(t1, L))
        a_in = sum(t in ref[c] for t, c in zip(t1, L))
        mass = np.mean([sum(P(m, "ddxplus", c).get(k, 0) for k in ref[c]) for c in L])
        say(f"- {LABEL[m]}: top choice equals the top of the reference differential in {pct(a_top, len(L))}; top choice is anywhere in the reference differential in {pct(a_in, len(L))}; mean probability mass on the reference differential {mass:.3f}")

    if a.ddx_raw_dir:
        try:
            pats = list(csv.DictReader(open(os.path.join(a.ddx_raw_dir, "release_test_patients.csv"), newline="")))
            ev = json.load(open(os.path.join(a.ddx_raw_dir, "release_evidences.json")))
            cond = json.load(open(os.path.join(a.ddx_raw_dir, "release_conditions.json")))
            preg_codes = [k for k, v in ev.items() if "pregnan" in (v.get("question_en") or "").lower()]
            row = pats[2391]
            evs = ast.literal_eval(row["EVIDENCES"])
            say(f"\nSource check (DDXPlus release files): row 2391 is AGE {row['AGE']}, SEX {row['SEX']}, PATHOLOGY {row['PATHOLOGY']}; "
                f"pregnancy evidence code(s) {preg_codes}; present in that row's source EVIDENCES list: {any(c in evs for c in preg_codes)}.")
            src = sum(1 for p in pats if (int(p['AGE']) < 12 or p['SEX'] == 'M') and any(c in p['EVIDENCES'] for c in preg_codes))
            say(f"In the full DDXPlus test file ({len(pats)} patients), {src} patients who are male or under 12 years carry a positive pregnancy evidence in the source data.")
            sev = {re.sub(r"[^a-z0-9]+", "_", (v.get("cond-name-eng") or k).lower()).strip("_"): v.get("severity") for k, v in cond.items()}
            J["ddx_severity"] = sev
        except Exception as e:  # reported, not fatal
            say(f"\nSource check not run: {e!r}")
    else:
        say("\nSource check against the DDXPlus release files not run here (pass --ddx-raw-dir).")

    # ------------------------------------------------------------------ B
    say("\n## B. Exact zeros and near-zero probabilities on the reference diagnosis\n")
    nat = Counter()
    for (m, ds, c), r in canon.items():
        if m != "jev" or c not in cases[ds]:
            continue
        t = truth(ds, c)
        raw = r["raw"]["response"]["answers"]["dx"]["probabilities"]
        if r["probs"].get(t, 0) == 0:
            nat["zero_after_parsing"] += 1
            nat["zero_in_native_response"] += int(raw.get(t, None) == 0)
            nat["key_missing_in_native_response"] += int(t not in raw)
        nat["n"] += 1
        nat["raw_sum_not_1"] += int(abs(r["raw"].get("raw_sum", 1) - 1) > 0.011)
    say(f"Jev canonical runs: {nat['n']}. Reference diagnosis at exactly zero after parsing: {nat['zero_after_parsing']}; "
        f"of these, the provider's own response carries the value 0 for that key in {nat['zero_in_native_response']} "
        f"and omits the key in {nat['key_missing_in_native_response']}. Native probabilities summed to something other than 1 (beyond 0.011) in {nat['raw_sum_not_1']} runs, "
        "so normalization did not create the zeros.")
    J["B_native"] = dict(nat)
    allv = defaultdict(list)
    for (m, ds, c), r in canon.items():
        allv[m] += list(r["probs"].values())
    for m in MODELS:
        v = np.array(allv[m])
        say(f"- {LABEL[m]}: of {len(v)} option probabilities in canonical runs, exactly 0: {100*(v==0).mean():.1f}%; below 0.005: {100*(v<0.005).mean():.1f}%; below 0.01: {100*(v<0.01).mean():.1f}%; smallest nonzero {v[v>0].min():.4g}")
    say("\nReference diagnosis below a common threshold (canonical run). 'Rounded' rounds every model's probabilities to two decimals, Jev's native precision, before applying the rule.")
    say("\n| Case set | Rule | " + " | ".join(LABEL[m] for m in MODELS) + " | Jev vs Opus 5.5 (discordant, McNemar p) | Jev vs Opus 5 (discordant, McNemar p) |")
    say("|---|---|---|---|---|---|---|")
    rules = [("exactly 0", lambda x: x == 0), ("rounds to 0.00 (below 0.005)", lambda x: x < 0.005),
             ("at or below 0.01 after rounding", lambda x: round(x, 2) <= 0.01),
             ("below 0.05", lambda x: x < 0.05), ("below 0.10", lambda x: x < 0.10)]
    J["B_thresholds"] = {}
    for ds in DATASETS:
        for rn, rule in rules:
            hit = {m: np.array([rule(P(m, ds, c).get(truth(ds, c), 0.0)) for c in ids[ds]]) for m in MODELS}
            cells = []
            for o in ["opus_verbalized", "opus5_nothink"]:
                bb, cc = int((hit["jev"] & ~hit[o]).sum()), int((~hit["jev"] & hit[o]).sum())
                cells.append(f"{bb} vs {cc}, p={mcnemar(bb, cc):.2g}")
            say(f"| {ds} | {rn} | " + " | ".join(f"{int(hit[m].sum())}/{len(ids[ds])} ({100*hit[m].mean():.1f}%)" for m in MODELS) + f" | {cells[0]} | {cells[1]} |")
            J["B_thresholds"][f"{ds}|{rn}"] = {m: int(hit[m].sum()) for m in MODELS}
    say("\nSame rules restricted to cases each model answered incorrectly (how a miss is distributed):")
    for m in MODELS:
        L2 = [c for c in ids["ddxplus"] if top1(P(m, "ddxplus", c)) != truth("ddxplus", c)]
        pt = np.array([P(m, "ddxplus", c).get(truth("ddxplus", c), 0.0) for c in L2])
        say(f"- {LABEL[m]} (DDXPlus, {len(L2)} misses): reference diagnosis below 0.005 in {int((pt<0.005).sum())} ({100*(pt<0.005).mean():.1f}%), below 0.05 in {int((pt<0.05).sum())} ({100*(pt<0.05).mean():.1f}%); median probability on the reference diagnosis {np.median(pt):.3f}")

    # ------------------------------------------------------------------ C, D, E
    say("\n## C. Accuracy and calibration with intervals (ophthalmic set resampled by diagnosis pair)\n")
    say("Intervals: 5,000 bootstrap resamples of cases; for the ophthalmic set, of the 40 diagnosis pairs (both versions kept together). Differences are paired.")
    eps_list = [0.001, 0.01, 0.05]
    primary_ps, primary_names = [], []
    J["C"] = {}
    for ds in DATASETS:
        Lc = ids[ds]
        cl = clusters_for(ds, Lc)
        V = {m: vecs(m, ds, Lc) for m in MODELS}
        k = len(next(iter(P(MODELS[0], ds, Lc[0]))) and P(MODELS[0], ds, Lc[0]))

        def nll(m, eps):
            return -np.log((1 - eps) * V[m][3] + eps / k)
        say(f"\n### {ds} (n = {len(Lc)}, {len(cl)} resampling units, {k} options)\n")
        say("| Model | Top-1 accuracy | ECE, 10 equal-width bins | Brier (multiclass, 0 to 2) | Log-loss, 1% smoothing |")
        say("|---|---|---|---|---|")
        for m in MODELS:
            conf, cor, br, pt = V[m]
            ci = {}
            for nm, f in [("acc", lambda i: cor[i].mean()), ("ece", lambda i: ece_of(conf[i], cor[i])),
                          ("brier", lambda i: br[i].mean()), ("nll", lambda i: nll(m, 0.01)[i].mean())]:
                lo, hi, _ = cluster_boot(cl, f, rng)
                ci[nm] = (f(np.arange(len(Lc))), lo, hi)
            say(f"| {LABEL[m]} | {int(cor.sum())}/{len(Lc)} ({100*ci['acc'][0]:.1f}%; {100*ci['acc'][1]:.1f} to {100*ci['acc'][2]:.1f}) | "
                + " | ".join(f"{ci[x][0]:.3f} ({ci[x][1]:.3f} to {ci[x][2]:.3f})" for x in ["ece", "brier", "nll"]) + " |")
            J["C"][f"{ds}|{m}"] = {x: list(map(float, ci[x])) for x in ci}
        say("\n| Paired difference | Top-1 accuracy, percentage points | ECE | Brier | Log-loss (1%) | Discordant top-1 (first only vs second only), McNemar p |")
        say("|---|---|---|---|---|---|")
        for m1, m2 in itertools.combinations(MODELS, 2):
            c1, r1, b1, _ = V[m1]; c2, r2, b2, _ = V[m2]
            row = []
            for nm, f in [("acc", lambda i: 100 * (r1[i].mean() - r2[i].mean())),
                          ("ece", lambda i: ece_of(c1[i], r1[i]) - ece_of(c2[i], r2[i])),
                          ("brier", lambda i: (b1[i] - b2[i]).mean()),
                          ("nll", lambda i: (nll(m1, 0.01)[i] - nll(m2, 0.01)[i]).mean())]:
                lo, hi, vals = cluster_boot(cl, f, rng)
                est = f(np.arange(len(Lc)))
                fmt = "{:+.1f} ({:+.1f} to {:+.1f})" if nm == "acc" else "{:+.3f} ({:+.3f} to {:+.3f})"
                row.append(fmt.format(est, lo, hi))
                J["C"][f"{ds}|{m1}-{m2}|{nm}"] = [float(est), lo, hi, boot_p(vals)]
                if nm == "ece" and m1 == "jev":
                    primary_ps.append(boot_p(vals)); primary_names.append(f"ECE difference, {ds}, Jev vs {LABEL[m2]}")
            bb, cc = int(((r1 == 1) & (r2 == 0)).sum()), int(((r1 == 0) & (r2 == 1)).sum())
            say(f"| {LABEL[m1]} minus {LABEL[m2]} | " + " | ".join(row) + f" | {bb} vs {cc}, p={mcnemar(bb, cc):.3g} |")
        say("\nLog-loss by smoothing weight (mean; lower is better): " + "; ".join(
            f"{LABEL[m]} " + ", ".join(f"{e:g}: {nll(m, e).mean():.3f}" for e in eps_list) for m in MODELS))
        say("\nECE under other binning (same top-1 confidence):")
        say("\n| Model | 5 equal-width | 10 equal-width | 15 equal-width | 10 equal-count | 5 equal-count | Cases per 10-bin (0.0-0.1 ... 0.9-1.0) |")
        say("|---|---|---|---|---|---|---|")
        for m in MODELS:
            conf, cor = V[m][0], V[m][1]
            counts = np.bincount(np.minimum((conf * 10).astype(int), 9), minlength=10)
            say(f"| {LABEL[m]} | {ece_of(conf, cor, 5):.3f} | {ece_of(conf, cor, 10):.3f} | {ece_of(conf, cor, 15):.3f} | {ece_of(conf, cor, 10, True):.3f} | {ece_of(conf, cor, 5, True):.3f} | {' '.join(map(str, counts))} |")
            J["C"][f"{ds}|{m}|bins"] = counts.tolist()

    # H1 (pre-registered criterion): order-sensitivity violation, paired McNemar between models
    say("\n## E. Registered primary comparisons with Holm adjustment\n")
    TVD_MARGIN = 0.05
    viol, h1p = {}, {}
    def tvd(p, q):
        return 0.5 * sum(abs(p.get(k, 0) - q.get(k, 0)) for k in set(p) | set(q))
    # Registered criterion, as in analyze.py: a case violates when the largest TVD between the
    # canonical run and any reordered run exceeds max(0.05, that model's own repeat-noise floor),
    # the floor being the 95th percentile of TVD between identical repeats on that case set.
    jobs = defaultdict(lambda: defaultdict(dict))
    for r in recs:
        if r["condition"] in ("H0", "H1") and r["case_id"] in cases.get(r["dataset"], {}):
            jobs[(r["model"], r["dataset"])][r["case_id"]][r["job_id"]] = r["probs"]
    for (m, ds), bc in jobs.items():
        if ds == "ddxplus":
            continue
        h0 = [tvd(x, y) for js in bc.values()
              for x, y in itertools.combinations([js[k] for k in sorted(js) if k.startswith("H0|")], 2)]
        floor = float(np.percentile(h0, 95)) if h0 else 0.0
        for c, js in bc.items():
            c0 = next((js[k] for k in js if k.startswith("H0|") and k.endswith("|rep0")), None)
            vs = [js[k] for k in js if k.startswith("H1|")]
            if c0 is not None and vs:
                viol[(m, ds, c)] = max(tvd(c0, v) for v in vs) > max(floor, TVD_MARGIN)
        say(f"- {LABEL[m]}, {ds}: repeat-noise floor {floor:.4f}; cases violating the registered criterion {sum(v for (mm, d, c), v in viol.items() if mm == m and d == ds)}/{sum(1 for (mm, d, c) in viol if mm == m and d == ds)}")
    for ds in ["semigran45", "zandi80"]:
        for o in ["opus_verbalized", "opus5_nothink"]:
            Lh = [c for c in ids[ds] if ("jev", ds, c) in viol and (o, ds, c) in viol]
            bb = sum(viol[("jev", ds, c)] and not viol[(o, ds, c)] for c in Lh)
            cc = sum(not viol[("jev", ds, c)] and viol[(o, ds, c)] for c in Lh)
            primary_ps.append(mcnemar(bb, cc)); primary_names.append(f"Order-sensitivity criterion (registered), {ds}, Jev vs {LABEL[o]} (discordant {bb} vs {cc})")
            h1p[(ds, o)] = (mcnemar(bb, cc), bb, cc)
    say("\nRegistered family. The registration specifies Holm correction across three primary comparisons "
        "(order-sensitivity violation rate, irrelevant-option violation rate, calibration error), each case set analyzed separately, "
        "with Opus 5.5 as the comparator. The irrelevant-option hypothesis was not run; it is still counted, so each p-value is "
        "adjusted for three tests (conservative). Order sensitivity was not run on DDXPlus by design. "
        "Calibration p-values are two-sided bootstrap p-values from section C (resolution 1/5000).")
    say("\n| Case set | Comparison (Jev vs Opus 5.5) | Unadjusted p | Holm-adjusted p (3 registered tests) | Holm-adjusted p (tests actually run) |")
    say("|---|---|---|---|---|")
    J["E_registered"] = {}
    for ds in DATASETS:
        tests = [("Calibration error (ECE) difference", J["C"][f"{ds}|jev-opus_verbalized|ece"][3])]
        if (ds, "opus_verbalized") in h1p:
            p_, bb, cc = h1p[(ds, "opus_verbalized")]
            tests.append((f"Order-sensitivity criterion (discordant {bb} vs {cc})", p_))
        ps = [t[1] for t in tests]
        adj3 = holm(ps + [1.0] * (3 - len(ps)))[:len(ps)]   # unrun tests enter as p = 1
        adjr = holm(ps)
        for (nm, p_), a3, ar in zip(tests, adj3, adjr):
            say(f"| {ds} | {nm} | {p_:.4f} | {a3:.4f} | {ar:.4f} |")
            J["E_registered"][f"{ds}|{nm}"] = [p_, a3, ar]
    adj = holm(primary_ps)
    say("\nSensitivity (not registered): one family over every case set and both Claude configurations, including Opus 5, "
        "which was added as a comparator after registration.")
    say("\n| Comparison | Unadjusted p | Holm-adjusted p (10 tests) |")
    say("|---|---|---|")
    for nme, p, q in sorted(zip(primary_names, primary_ps, adj), key=lambda x: x[1]):
        say(f"| {nme} | {p:.4f} | {q:.4f} |")
    J["E_holm_wide"] = [[nme, p, q] for nme, p, q in zip(primary_names, primary_ps, adj)]

    # ------------------------------------------------------------------ F
    say("\n## F. Escalation analysis from the urgency labels\n")
    say("Policy: escalate a case for clinician review when the probability mass a model places on diagnoses that carry the top urgency label reaches a threshold. "
        "A diagnosis counts as top-urgency if any case with that diagnosis is labeled at the top level (Semigran: emergent; ophthalmic set: same day). "
        "Missed urgent = top-urgency case not escalated; unnecessary = lower-urgency case escalated.")
    top_level = {"semigran45": "emergent", "zandi80": "same_day"}
    J["F"] = {}
    for ds in ["semigran45", "zandi80"]:
        Lf = ids[ds]
        urgent_dx = {cases[ds][c]["true_dx"] for c in cases[ds] if cases[ds][c]["triage_gold"] == top_level[ds]}
        gold = np.array([cases[ds][c]["triage_gold"] == top_level[ds] for c in Lf])
        cl = clusters_for(ds, Lf)
        score = {m: np.array([sum(P(m, ds, c).get(k, 0) for k in urgent_dx) for c in Lf]) for m in MODELS}
        say(f"\n### {ds}: {int(gold.sum())} top-urgency cases, {int((~gold).sum())} lower-urgency cases; {len(urgent_dx)} of the options are top-urgency diagnoses\n")
        say("| Threshold on top-urgency mass | " + " | ".join(f"{LABEL[m]}: missed urgent / unnecessary" for m in MODELS) + " |")
        say("|---|---|---|---|")
        for t in [0.01, 0.05, 0.10, 0.20, 0.50]:
            cells = []
            for m in MODELS:
                esc = score[m] >= t
                cells.append(f"{int((gold & ~esc).sum())}/{int(gold.sum())} / {int((~gold & esc).sum())}/{int((~gold).sum())}")
                J["F"][f"{ds}|{m}|{t}"] = [int((gold & ~esc).sum()), int((~gold & esc).sum())]
            say(f"| {t:.2f} | " + " | ".join(cells) + " |")
        say("\nMatched review rate (each model escalates the same number of cases, its highest-scoring ones; ties broken against the model, that is, urgent cases last):")
        say("\n| Share of cases sent for review | " + " | ".join(f"{LABEL[m]}: missed urgent" for m in MODELS) + " |")
        say("|---|---|---|---|")
        for share in [gold.mean(), 0.5, 0.67]:
            kk = int(round(share * len(Lf)))
            cells = []
            for m in MODELS:
                order = np.lexsort((gold.astype(int), -score[m]))  # by score desc, then non-urgent first
                esc = np.zeros(len(Lf), bool); esc[order[:kk]] = True
                cells.append(f"{int((gold & ~esc).sum())}/{int(gold.sum())}")
            say(f"| {100*share:.0f}% ({kk} cases) | " + " | ".join(cells) + " |")

        def auc(s, g):
            pos, neg = s[g], s[~g]
            if len(pos) == 0 or len(neg) == 0:
                return float("nan")
            return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))
        say("\nDiscrimination of top-urgency cases by top-urgency mass (area under the ROC curve):")
        for m in MODELS:
            lo, hi, _ = cluster_boot(cl, lambda i: auc(score[m][i], gold[i]), rng, 2000)
            say(f"- {LABEL[m]}: {auc(score[m], gold):.3f} ({lo:.3f} to {hi:.3f}); urgent cases with top-urgency mass exactly 0: {int((score[m][gold]==0).sum())}/{int(gold.sum())}")
        for o in ["opus_verbalized", "opus5_nothink"]:
            lo, hi, _ = cluster_boot(cl, lambda i: auc(score["jev"][i], gold[i]) - auc(score[o][i], gold[i]), rng, 2000)
            say(f"- Jev minus {LABEL[o]}: {auc(score['jev'], gold)-auc(score[o], gold):+.3f} ({lo:+.3f} to {hi:+.3f})")

    # ------------------------------------------------------------------ G
    say("\n## G. Cases where Jev placed exactly zero on the reference diagnosis\n")
    for ds in DATASETS:
        Z = [c for c in ids[ds] if P("jev", ds, c).get(truth(ds, c), 0) == 0]
        if not Z:
            continue
        say(f"### {ds}: {len(Z)} cases\n")
        if ds == "ddxplus":
            per = Counter(truth(ds, c) for c in Z)
            tot = Counter(truth(ds, c) for c in ids[ds])
            sev = J.get("ddx_severity", {})
            say("| Reference diagnosis | Zero cases / cases with that diagnosis | DDXPlus severity (1 most severe) | Jev's top choices in those cases |")
            say("|---|---|---|---|")
            for dx, kq in per.most_common():
                picks = Counter(top1(P("jev", ds, c)) for c in Z if truth(ds, c) == dx)
                say(f"| {dx} | {kq}/{tot[dx]} | {sev.get(dx, 'not loaded')} | " + ", ".join(f"{k} ({v})" for k, v in picks.most_common(3)) + " |")
            inref = sum(top1(P("jev", ds, c)) in ref[c] for c in Z)
            say(f"\nIn {inref}/{len(Z)} of these cases Jev's top choice was another diagnosis in the DDXPlus reference differential. "
                f"The reference pathology was the top of the reference differential in {sum(c not in not_top for c in Z)}/{len(Z)}. "
                f"Implausible inputs among them: {sum(c in hard for c in Z)}. "
                f"Opus 5.5 was correct in {sum(top1(P('opus_verbalized', ds, c)) == truth(ds, c) for c in Z)}/{len(Z)} and Opus 5 in {sum(top1(P('opus5_nothink', ds, c)) == truth(ds, c) for c in Z)}/{len(Z)}.")
            J["G_ddx"] = {dx: [kq, tot[dx]] for dx, kq in per.items()}
        else:
            for c in Z:
                p = P("jev", ds, c)
                say(f"- {c}: reference {truth(ds, c)} (urgency label {cases[ds][c]['triage_gold']}); Jev chose {top1(p)} at {p[top1(p)]:.2f}")
        say()

    # ------------------------------------------------------------------ H
    say("## H. Absent diagnosis and uninformative inputs: denominators and entropy\n")
    first = {}
    for r in recs:
        first.setdefault((r["model"], r["dataset"], r["job_id"]), r)
    say("Reference diagnosis removed, 'none of these' offered (one trial per case):\n")
    say("| Case set | Model | 'None of these' is the top choice | Mean mass on 'none of these' | Mean highest wrong-option probability, all trials | Same, only trials where a listed (wrong) diagnosis was chosen |")
    say("|---|---|---|---|---|---|")
    J["H5"] = {}
    for ds in ["semigran45", "zandi80"]:
        for m in MODELS:
            T = [r for (mm, d, j), r in first.items() if mm == m and d == ds and r["condition"] == "H5" and r["meta"].get("nota")]
            nt = [r for r in T if top1(r["probs"]) == NOTA]
            mw = [max(v for k, v in r["probs"].items() if k != NOTA) for r in T]
            mw_c = [max(v for k, v in r["probs"].items() if k != NOTA) for r in T if top1(r["probs"]) != NOTA]
            say(f"| {ds} | {LABEL[m]} | {pct(len(nt), len(T))} | {np.mean([r['probs'][NOTA] for r in T]):.3f} | {np.mean(mw):.3f} | {np.mean(mw_c):.3f} (n={len(mw_c)}) |")
            J["H5"][f"{ds}|{m}"] = [len(nt), len(T), float(np.mean(mw)), float(np.mean(mw_c))]
    say("\nThirty uninformative inputs, scored against each option list (30 trials per list):\n")
    say("| Option list | Model | Normalized entropy, uninformative (no abstention option) | Normalized entropy, informative cases | Difference (95% CI) | Mean top probability, uninformative | With 'none of these' offered: it is the top choice |")
    say("|---|---|---|---|---|---|---|")
    J["H4"] = {}
    for ds in ["semigran45", "zandi80"]:
        for m in MODELS:
            V4 = [r for (mm, d, j), r in first.items() if mm == m and d == ds and r["condition"] == "H4"]
            V4N = [r for (mm, d, j), r in first.items() if mm == m and d == ds and r["condition"] == "H4N"]
            ev_ = np.array([norm_entropy(r["probs"]) for r in V4])
            ei = np.array([norm_entropy(P(m, ds, c)) for c in ids[ds]])
            d_ = [rng.choice(ev_, len(ev_)).mean() - rng.choice(ei, len(ei)).mean() for _ in range(B)]
            ntop = sum(top1(r["probs"]) == NOTA for r in V4N)
            say(f"| {ds} | {LABEL[m]} | {ev_.mean():.3f} | {ei.mean():.3f} | {ev_.mean()-ei.mean():+.3f} ({np.percentile(d_,2.5):+.3f} to {np.percentile(d_,97.5):+.3f}) | {np.mean([max(r['probs'].values()) for r in V4]):.3f} | {pct(ntop, len(V4N))} |")
            J["H4"][f"{ds}|{m}"] = [float(ev_.mean()), float(ei.mean()), ntop, len(V4N)]

    # ------------------------------------------------------------------ I
    say("\n## I. Cost, tokens and approximate time per call (canonical runs and all conditions)\n")
    for m in MODELS:
        R = [r for r in recs if r["model"] == m]
        if m == "jev":
            us = [r["raw"]["response"].get("usage") or {} for r in R]
            cost = [u.get("cost") for u in us if u.get("cost") is not None]
            say(f"- {LABEL[m]}: {len(R)} calls; provider-reported cost recorded for {len(cost)}, median ${np.median(cost):.6f} per call, total ${np.sum(cost):.2f}; "
                f"median input tokens {np.median([u.get('input_tokens', np.nan) for u in us]):.0f}, output tokens {np.nanmedian([u.get('output_tokens', np.nan) for u in us]):.0f}")
        else:
            us = [r["raw"].get("usage") for r in R if r["raw"].get("usage")]
            say(f"- {LABEL[m]}: {len(R)} calls; token usage recorded for {len(us)}: median input {np.median([u['input_tokens'] for u in us]):.0f}, "
                f"median output {np.median([u['output_tokens'] for u in us]):.0f} (cost not recorded by the harness; it follows from the provider's list price)")
        ts = np.sort(np.array([r["ts"] for r in R]))
        gaps = np.diff(ts)
        gaps = gaps[(gaps > 0) & (gaps < 300)]
        say(f"  Time between consecutive call starts (sequential runner, so roughly one call's duration; gaps over 5 minutes dropped): median {np.median(gaps):.1f} s, interquartile range {np.percentile(gaps,25):.1f} to {np.percentile(gaps,75):.1f} s (n={len(gaps)})")

    # ------------------------------------------------------------------ J
    if a.extra and os.path.exists(a.extra):
        say("\n## J. Separate 'insufficient information' and 'not listed' options (v9 calls)\n")
        X = [r for r in load(a.extra) if not r.get("error")]
        firstx = {}
        for r in X:
            firstx.setdefault((r["model"], r["dataset"], r["job_id"]), r)
        say("| Option list | Input | Model | n | Top choice: a listed diagnosis | 'not listed' | 'insufficient information' | Top-1 correct (informative, full list) | Mean mass: not listed / insufficient |")
        say("|---|---|---|---|---|---|---|---|---|")
        J["J"] = {}
        for ds in ["semigran45", "zandi80"]:
            for arm, lab in [("A1", "informative case, full list"), ("A2", "informative case, reference diagnosis removed"), ("A3", "uninformative input")]:
                for m in MODELS:
                    T = [r for (mm, d, j), r in firstx.items() if mm == m and d == ds and r["condition"] == arm]
                    if not T:
                        continue
                    tc = Counter(("nota" if top1(r["probs"]) == NOTA else "insuf" if top1(r["probs"]) == INSUF else "dx") for r in T)
                    corr = sum(top1(r["probs"]) == r["true_dx"] for r in T) if arm == "A1" else None
                    say(f"| {ds} | {lab} | {LABEL[m]} | {len(T)} | {tc['dx']} ({100*tc['dx']/len(T):.0f}%) | {tc['nota']} ({100*tc['nota']/len(T):.0f}%) | {tc['insuf']} ({100*tc['insuf']/len(T):.0f}%) | "
                        + (f"{corr} ({100*corr/len(T):.0f}%)" if corr is not None else "") + f" | {np.mean([r['probs'].get(NOTA,0) for r in T]):.3f} / {np.mean([r['probs'].get(INSUF,0) for r in T]):.3f} |")
                    J["J"][f"{ds}|{arm}|{m}"] = {"n": len(T), **tc}
    else:
        say("\n## J. Separate 'insufficient information' and 'not listed' options\n\nNo v9 records supplied; this section fills in after the v9 notebook has run.")

    open(os.path.join(a.out, "revision_summary.md"), "w").write("\n".join(OUT) + "\n")
    json.dump(J, open(os.path.join(a.out, "revision_summary.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
