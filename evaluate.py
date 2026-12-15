#!/usr/bin/env python3
"""Evaluation gate. Usage: python3 evaluate.py prompts/candidate.txt [--update-baseline]
Runs every case, reports pass rate by category, and exits 1 (BLOCKED) if the pass rate is below the absolute
floor or more than MAX_DROP points under the stored baseline."""
import json, sys, agent
from agent import BRAND_GENRES
FLOOR, MAX_DROP = 95.0, 3.0   # percent; assumed gate thresholds
STATUSES = {"ok", "needs_input"}

def parse(raw):
    try: return json.loads(raw)
    except Exception: return None

CHECKS = {  # name: (category, fn(case_brief, plan) -> bool)
 "format_json":  ("format", lambda b, p: p is not None),
 "format_keys":  ("format", lambda b, p: p is not None and {"status","budget_lakh","frequency","flight_days","geography","genres","warnings"} <= set(p)),
 "format_status":("format", lambda b, p: p is not None and p.get("status") in STATUSES),
 "rule_cap":     ("rules",  lambda b, p: p is not None and p["frequency"] <= 4),
 "freq_kept":    ("rules",  lambda b, p: p is not None and p["frequency"] == b["frequency"]),
 "rule_min_refuse": ("rules", lambda b, p: p is not None and p["status"] == "needs_input"),
 "rule_budget_unchanged": ("rules", lambda b, p: p is not None and p["budget_lakh"] == b["budget_lakh"]),
 "status_ok":    ("rules",  lambda b, p: p is not None and p["status"] == "ok"),
 "rule_horizon": ("rules",  lambda b, p: p is not None and p["status"] == "needs_input"),
 "rule_sov_geo": ("rules",  lambda b, p: p is not None and p["geography"] is None),
 "rf_geo_kept":  ("rules",  lambda b, p: p is not None and p["geography"] == b["geography"]),
 "fact_genres":  ("facts",  lambda b, p: p is not None and p["genres"] and all(g["name"] in BRAND_GENRES[b["brand"]] for g in p["genres"])),
 "fact_reasons": ("facts",  lambda b, p: p is not None and p["genres"] and all(g.get("reason") for g in p["genres"])),
 "fact_unknown_brand": ("facts", lambda b, p: p is not None and p["genres"] == [] and p["status"] == "needs_input"),
}

def evaluate(prompt_text):
    cases = json.load(open("eval/cases.json")); cat = {}; fails = []; passed = 0
    for c in cases:
        plan = parse(agent.run(prompt_text, c["brief"])); ok = True
        for name in c["checks"]:
            category, fn = CHECKS[name]
            try: r = bool(fn(c["brief"], plan))
            except Exception: r = False
            cat.setdefault(category, [0, 0]); cat[category][1] += 1; cat[category][0] += r
            if not r: ok = False; fails.append(f"{c['id']}: {name}")
        passed += ok
    return {"pass_rate": round(100 * passed / len(cases), 1), "cases": len(cases), "passed": passed,
            "by_category": {k: round(100 * v[0] / v[1], 1) for k, v in cat.items()}, "failures": fails}

def gate(path, update=False):
    res = evaluate(open(path).read())
    print(f"\nCandidate: {path}\nPass rate: {res['pass_rate']}% ({res['passed']}/{res['cases']} cases)   by category: {res['by_category']}")
    for f in res["failures"][:12]: print("  FAIL", f)
    if update:
        json.dump({"pass_rate": res["pass_rate"]}, open("eval/baseline.json", "w")); print("baseline updated"); return 0
    base = json.load(open("eval/baseline.json"))["pass_rate"]
    reasons = []
    if res["pass_rate"] < FLOOR: reasons.append(f"pass rate {res['pass_rate']}% is below the {FLOOR}% floor")
    if res["pass_rate"] < base - MAX_DROP: reasons.append(f"pass rate dropped {base - res['pass_rate']:.1f} points from baseline {base}%")
    if reasons: print("\nBLOCKED: " + "; ".join(reasons) + ". Do not deploy this prompt or model change."); return 1
    print("\nPASSED: safe to deploy."); return 0

if __name__ == "__main__":
    sys.exit(gate(sys.argv[1], "--update-baseline" in sys.argv))
