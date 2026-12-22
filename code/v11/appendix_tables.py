"""v11: tables for Multimedia Appendices 2 and 3 of the manuscript. No model calls.

Usage: python appendix_tables.py --results results/results.jsonl.gz --extra results/results_v9.jsonl.gz \
           --data data --out results/appendix_v11

Writes
  response_handling.md      how often a response had to be rescaled, carried a key that is not on
                            the option list, or omitted a listed key (Appendix 2)
  flagged_ddxplus_cases.csv the DDXPlus cases flagged by the rule-based screen, with the rule and
                            the finding that triggered it (Appendix 3). The rules are those of
                            code/v10/revision_analysis.py, section A, copied unchanged.
"""
import argparse
import collections
import csv
import gzip
import json
import os
import re

import numpy as np

MODELS = [("jev", "Jev 1.13"), ("opus5_nothink", "Opus 5 (reasoning off)"), ("opus_verbalized", "Opus 5.5 (reasoning on)")]
PREG = "Do you think you are pregnant or are you currently pregnant"
ADULT_ONLY = {"smoke cigarettes": 10, "drink alcohol excessively": 10, "drink coffee or tea": 5,
              "intravenous drug": 10, "sexual": 12, "sexually": 12, "menopause": 30,
              "work in": 12, "worked in": 12, "do you work": 12, "construction": 12,
              "agriculture": 12, "mining": 12}


def read(path):
    with gzip.open(path, "rt") as f:
        return [json.loads(line) for line in f]


def parsed(r):
    m = re.search(r"\{.*\}", (r.get("raw") or {}).get("text") or "", re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except ValueError:
        return {}


def canonical(r):
    return r["job_id"].startswith("H0|") and r["job_id"].endswith("|rep0")


def handling(recs, label, out):
    out.append(f"\n## {label}\n")
    out.append("| Model | Valid responses | Failed after retries | Sum differs from 1 by more than 0.02 | by more than 0.05 | by more than 0.10 | Range of sums | Key not on the list | Listed key omitted |")
    out.append("|---|---|---|---|---|---|---|---|---|")
    for m, name in MODELS:
        ok = [r for r in recs if r["model"] == m and not r.get("error")]
        done = {r["job_id"] for r in ok}
        failed = len({r["job_id"] for r in recs if r["model"] == m and r.get("error")} - done)
        s = np.array([r["raw"]["raw_sum"] for r in ok])
        unk = sum(1 for r in ok if r["raw"].get("unknown_keys"))
        om = 0 if m == "jev" else sum(1 for r in ok if any(k not in parsed(r) for k in r["probs"]))
        d = abs(s - 1)
        out.append(f"| {name} | {len(ok)} | {failed} | {(d > 0.02).sum()} | {(d > 0.05).sum()} | {(d > 0.10).sum()} | {s.min():.3f} to {s.max():.3f} | {unk} | {om} |")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", required=True)
    ap.add_argument("--extra", required=True)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    recs, extra = read(a.results), read(a.extra)
    names = dict(MODELS)
    recs = [r for r in recs if r["model"] in names]
    out = ["# Response handling (Multimedia Appendix 2)"]
    handling(recs, "Registered and exploratory calls (all conditions)", out)
    handling([r for r in recs if canonical(r)], "Canonical runs only (the runs behind accuracy and calibration)", out)
    handling(extra, "Calls of 15 December 2026 (two abstention options)", out)
    out.append("\n## Keys that are not on the option list, by condition\n")
    out.append("| Model | Condition | Responses | With a key not on the list | Median probability on such keys | Maximum | Listed options sum to less than 0.5 | Most frequent such keys |")
    out.append("|---|---|---|---|---|---|---|---|")
    for m, name in MODELS[1:]:
        groups = collections.defaultdict(list)
        for r in recs:
            if r["model"] == m and not r.get("error"):
                c = r["condition"]
                if c == "H5":
                    c = "H5, with 'none of these'" if r["job_id"].endswith("|nota") else "H5, without 'none of these'"
                groups[c].append(r)
        for c in sorted(groups):
            x = groups[c]
            unk = [r for r in x if r["raw"].get("unknown_keys")]
            mass = [sum(float(v) for k, v in parsed(r).items() if k not in r["probs"] and isinstance(v, (int, float))) for r in unk]
            low = sum(1 for r in x if r["raw"]["raw_sum"] < 0.5)
            top = ", ".join(k for k, _ in collections.Counter(k for r in unk for k in r["raw"]["unknown_keys"]).most_common(3))
            out.append(f"| {name} | {c} | {len(x)} | {len(unk)} | {np.median(mass):.2f} | {max(mass):.2f} | {low} | {top} |" if unk
                       else f"| {name} | {c} | {len(x)} | 0 | | | {low} | |")
    out.append("\n## Effect of rescaling on one reported value\n")
    for ds in ("semigran45", "zandi80"):
        x = [r for r in recs if r["model"] == "opus5_nothink" and r["condition"] == "H4" and r["dataset"] == ds and not r.get("error")]
        a1 = np.mean([max(r["probs"].values()) for r in x])
        a0 = np.mean([max(float(v) for k, v in parsed(r).items() if k in r["probs"]) for r in x])
        out.append(f"- Opus 5, uninformative inputs, forced choice, {ds} list: mean top probability {a1:.3f} as analysed; {a0:.3f} before rescaling.")
    s = np.array([r["raw"]["raw_sum"] for r in recs + extra if r["model"] == "jev" and not r.get("error")])
    out.append(f"\nJev: {len(s)} responses; native sum exactly 1.00 in {(np.round(s, 2) == 1.0).sum()} and 0.99 in {(np.round(s, 2) == 0.99).sum()}.")
    with open(os.path.join(a.out, "response_handling.md"), "w") as f:
        f.write("\n".join(out) + "\n")

    # flagged DDXPlus cases (rules copied from code/v10/revision_analysis.py, section A)
    opts = json.load(open(os.path.join(a.data, "ddxplus_options.json")))
    opts = opts.get("ddxplus", opts)
    opts = opts.get("options", opts)
    age_re = re.compile(r"^(\d+)-year-old (male|female)")
    rows = []
    for r in csv.DictReader(open(os.path.join(a.data, "ddxplus_cases.csv"), newline="")):
        m = age_re.match(r["text"])
        age, sex = int(m.group(1)), m.group(2)
        yes = [s.strip()[len("Answers yes to: "):] for s in r["text"].split(". ") if s.strip().startswith("Answers yes to: ")]
        rules, finds = [], []
        if any(PREG in y for y in yes):
            rule = "Pregnancy, male" if sex == "male" else "Pregnancy, age under 12 years" if age < 12 else "Pregnancy, age over 55 years" if age > 55 else None
            if rule:
                rules.append(rule)
                finds.append(PREG)
        for kw, minage in ADULT_ONLY.items():
            if age < minage and any(kw in y.lower() for y in yes):
                rules.append("Adult behavior in a young child")
                finds.append(next(y for y in yes if kw in y.lower()))
                break
        if rules:
            rows.append({"case_id": r["case_id"], "age_years": age, "sex": sex, "reference_diagnosis": opts.get(r["true_dx"], r["true_dx"]),
                         "rule": "; ".join(rules), "finding": "; ".join(finds)})
    rows.sort(key=lambda x: (x["rule"], x["age_years"], x["case_id"]))
    with open(os.path.join(a.out, "flagged_ddxplus_cases.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote response_handling.md and flagged_ddxplus_cases.csv ({len(rows)} flagged cases) to {a.out}")
    print(collections.Counter(x["rule"] for x in rows))
    print(collections.Counter(f for x in rows for f in x["finding"].split("; ")))


if __name__ == "__main__":
    main()
