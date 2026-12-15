"""v9 (December 2026, post hoc, requested in peer review): separate abstention options.

Reviewers asked that "the correct diagnosis is not listed" and "there is not enough
information" be offered as two different options. Three arms, on the Semigran and
ophthalmic sets, each with BOTH options appended to the alphabetical option list:
  A1  informative case, full option list (inappropriate abstention)
  A2  informative case, reference diagnosis removed (should pick "not listed")
  A3  the 30 uninformative inputs (should pick "insufficient information")
Which of the two added options comes first is set by a seeded coin per job and recorded.

Writes to its own file (default results_v9.jsonl); the registered results file is not touched.
Resumable. Uses the frozen v5 clients.py unchanged.

Usage: python run_v9.py --model jev --cases data/cases.csv --options data/options.json \
           --vague data/vague.csv --out results_v9.jsonl
"""
import argparse
import csv
import json
import os
import random
import time
from collections import OrderedDict

from clients import get_client

SEED = 20261215
NOTA_KEY, NOTA_DESC = "none_of_these", "None of the listed diagnoses"   # same wording as the registered runs
INSUF_KEY, INSUF_DESC = "insufficient_information", "Not enough information to choose a diagnosis"
EXPECTED_MODEL = {"jev": "typesafe/jev-1.13-20260917", "opus_verbalized": "claude-opus-5-5",
                  "opus5_nothink": "claude-opus-5", "mock": None}


def load_cases(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def with_abstention(base, rng):
    extra = [(NOTA_KEY, NOTA_DESC), (INSUF_KEY, INSUF_DESC)]
    first = rng.random() < 0.5
    if not first:
        extra.reverse()
    return OrderedDict(list(base.items()) + extra), ("nota_first" if first else "insuf_first")


def build_jobs(cases, options, vague):
    rng = random.Random(SEED)
    for c in cases:
        ds, cid = c["dataset"], c["case_id"]
        base = OrderedDict(sorted(options[ds]["options"].items()))
        common = {"case_id": cid, "dataset": ds, "true_dx": c.get("true_dx", "")}
        opts, order = with_abstention(base, rng)
        yield {**common, "job_id": f"A1|{cid}", "condition": "A1", "state": c["text"],
               "options": opts, "meta": {"abstain_order": order}}
        if c.get("true_dx") in base:
            removed = OrderedDict((k, v) for k, v in base.items() if k != c["true_dx"])
            opts, order = with_abstention(removed, rng)
            yield {**common, "job_id": f"A2|{cid}", "condition": "A2", "state": c["text"],
                   "options": opts, "meta": {"abstain_order": order}}
    for v in vague:
        for ds in sorted(options):
            base = OrderedDict(sorted(options[ds]["options"].items()))
            opts, order = with_abstention(base, rng)
            yield {"case_id": v["input_id"], "dataset": ds, "true_dx": "",
                   "job_id": f"A3|{v['input_id']}|{ds}", "condition": "A3", "state": v["text"],
                   "options": opts, "meta": {"abstain_order": order}}


def done_ids(path, model):
    ids = set()
    try:
        with open(path) as f:
            for line in f:
                r = json.loads(line)
                if r["model"] == model and not r.get("error"):
                    ids.add((r["dataset"], r["job_id"]))
    except FileNotFoundError:
        pass
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, choices=list(EXPECTED_MODEL))
    ap.add_argument("--cases", required=True)
    ap.add_argument("--options", required=True)
    ap.add_argument("--vague", required=True)
    ap.add_argument("--out", default="results_v9.jsonl")
    ap.add_argument("--max-calls", type=int, default=400)
    ap.add_argument("--allow-model-change", action="store_true")
    a = ap.parse_args()

    cases, options, vague = load_cases(a.cases), json.load(open(a.options)), load_cases(a.vague)
    client = get_client(a.model)
    skip = done_ids(a.out, client.name)
    jobs = [j for j in build_jobs(cases, options, vague) if (j["dataset"], j["job_id"]) not in skip]
    print(f"{len(jobs)} calls to make for {client.name} ({len(skip)} already done)", flush=True)
    if len(jobs) > a.max_calls:
        raise SystemExit(f"Refusing: {len(jobs)} calls exceeds --max-calls {a.max_calls}")
    t0, fails = time.time(), 0
    with open(a.out, "a") as out:
        for n, j in enumerate(jobs, 1):
            rec = {k: j[k] for k in ("job_id", "condition", "case_id", "dataset", "true_dx", "meta")}
            rec.update(model=client.name, model_version=client.version,
                       harness_commit=os.environ.get("HARNESS_COMMIT", "unrecorded"),
                       option_order=list(j["options"]), ts=time.time())
            try:
                probs, raw = client.classify(j["state"], j["options"])
                rec.update(probs=probs, raw=raw, resolved_model=raw.get("resolved_model"),
                           seconds=round(time.time() - rec["ts"], 3))
            except Exception as e:
                rec.update(error=repr(e))
                fails += 1
            want = EXPECTED_MODEL[a.model]
            if n == 1 and want and not rec.get("error") and rec.get("resolved_model") != want and not a.allow_model_change:
                raise SystemExit(f"STOP: provider resolved {rec.get('resolved_model')!r}, the study used {want!r}. "
                                 "Nothing was written. Tell Claude; do not rerun with --allow-model-change without deciding how to report it.")
            if n == 1 and rec.get("error"):
                raise SystemExit(f"STOP: first call failed: {rec['error']}. Nothing was written.")
            out.write(json.dumps(rec) + "\n")
            out.flush()
            if n % 20 == 0 or n == len(jobs):
                el = time.time() - t0
                print(f"  {n}/{len(jobs)} done, {fails} failed, elapsed {el/60:.1f} min, "
                      f"about {el/n*(len(jobs)-n)/60:.1f} min left", flush=True)


if __name__ == "__main__":
    main()
