"""Summaries of the release campaign. Reads campaign/, writes summary_campaign.json."""
import json, collections, math
V = sorted({f.name.split("_")[0] for f in __import__("pathlib").Path("campaign").glob("*.json")})
L = lambda v, s, h=0: json.load(open(f"campaign/{v}_{s}_{h}.json"))["out"]
S = {}
for v in V:
    P, A, D = L(v, "P"), L(v, "A"), [L(v, "D", h) for h in range(4)]
    Z = L(v, "S"); R = Z["rows"]; q = {}
    n = lambda k, b: sum(r.get(k) == b for r in P)
    q["P"] = {"n": len(P), "raised": sum("raised" in r for r in P), "errors": sum(str(x).startswith("error") for r in P for x in r.values()),
      "out": n("output_equiv", "reject"), "perm": n("perm_search", "reject"), "dist": n("distribution", "reject"), "exact": n("exact_operator", "reject"),
      "tracker": n("phase_tracker", "reject"), "probe_phase": n("probe", "phase"), "probe_sem": n("probe", "semantic_or_layout"), "contract": n("contract", "reject"),
      "mr1": n("mr1", "reject"), "mr1_trivial_init": sum(r["mr1"] == "reject" and r["init_trivial"] for r in P), "mr1_assessed": sum(r["mr1"] != "n/a" for r in P),
      "mr1_assessed_trivial": sum(r["mr1"] != "n/a" and r["init_trivial"] for r in P),
      "agree": sum((r["exact_operator"] == "accept") == (r["probe"] == "accept") for r in P),
      "phase_circuits": len({r["circ"] for r in P if r["probe"] == "phase"}), "phase_cells": dict(collections.Counter(f"{r['basis']}/O{r['opt']}" for r in P if r["probe"] == "phase")),
      "deltas": sorted({round(abs(r["phase_delta"]), 4) for r in P if r["probe"] == "phase"}),
      "qcec": dict(collections.Counter(r["qcec"] for r in P)), "qcec_on_phase": dict(collections.Counter(r["qcec"] for r in P if r["probe"] == "phase")),
      "qcec_on_clean": dict(collections.Counter(r["qcec"] for r in P if r["exact_operator"] == "accept"))}
    q["A"] = {"n": len(A), "raised": sum("raised" in r for r in A), "probe": dict(collections.Counter(r.get("probe") for r in A)), "old_phase_na": sum(r.get("old_phase") == "n/a" for r in A), "old_out_na": sum(r.get("old_out") == "n/a" for r in A), "contract": sum(r.get("old_contract") == "reject" for r in A), "phase_circuits": len({r["circ"] for r in A if r.get("probe") == "phase"})}
    ps = collections.defaultdict(collections.Counter)
    for r in R:
        k = "raised" if "raised" in r else "elides" if r.get("elides") else "out_reject" if r["output_equiv"] == "reject" else "phase" if r["phase_tracker"] == "reject" else "accept"
        ps[r["pass"]][k] += 1
        if "raised" not in r and not r.get("elides"):
            if r["contract"] == "reject": ps[r["pass"]]["contract_reject"] += 1
            if r["mr1"] == "reject": ps[r["pass"]]["mr1_reject"] += 1
    q["S"] = {"passes": len(ps), "rows": len(R), "findings": {p: dict(c) for p, c in ps.items() if set(c) - {"accept", "elides"}}}
    raw = dagd = met = 0; which = []
    for k in D[0]:
        x = [d[k] for d in D]
        if len({y["raw"] for y in x}) > 1:
            raw += 1; which.append(k)
            if len({(y["dag"], str(y["lay"])) for y in x}) > 1: dagd += 1
            if len({(y["n2"], y["depth"]) for y in x}) > 1: met += 1
    q["D"] = {"configs": len(D[0]), "raw_differs": raw, "dag_or_layout_differs": dagd, "cost_differs": met, "which": which[:12]}
    S[v] = q
json.dump(S, open("summary_campaign.json", "w"), indent=1)
if __name__ == "__main__":
    for v, q in S.items(): print(v, {k: x for k, x in q["P"].items() if k not in ("qcec",)}, "\n   A", q["A"], "\n   D", q["D"])
    for v in V: print(v, S[v]["S"]["passes"], S[v]["S"]["rows"], {p: c for p, c in S[v]["S"]["findings"].items() if set(c) & {"phase", "out_reject", "contract_reject"}})
