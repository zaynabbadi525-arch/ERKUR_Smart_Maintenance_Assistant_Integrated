import csv, sys, json
from assistant import MaintenanceAssistant
path = sys.argv[1] if len(sys.argv) > 1 else "rag_chunks_combined.csv"
a = MaintenanceAssistant(path)
tests = [
 ("Machine M14860 shows 1300 rpm and 40 Nm torque, drive motor not running, what should I check?", "PWF", 0.80),
 ("Tool wear is 240 min, pump vane looks worn, what to replace?", "TWF", 0.90),
 ("Product pump is hot and product is smearing, temperature too high", "HDF", 0.70),
 ("Pump rotor jammed and filling pressure is too high", "OSF", 0.75),
 ("Unexplained fault, machine stopped, error message on screen", "RNF", 0.40),
 ("How do I clean the machine daily?", None, None),
 ("Normal operation, is the safety switch check required before start?", "Normal", 0.95),
 ("", None, None),                       # empty
 ("help", None, None),                   # ambiguous
 ("how do I bake a cake", None, None),   # unsupported
 ("What is the price of the machine in Jordan?", None, None),  # not in documents
]
rows = []
for q, pc, conf in tests:
    r = a.answer(q, pc, conf)
    ev = r.get("evidence", [])
    top = ev[0] if ev else {}
    print(f"\nQ: {q!r} | pred={pc}\n -> {r['status']}\n    entities={r.get('entities')}")
    for e in ev[:2]:
        print(f"    [{e['score']}] {e['id']} | {e['section']} | {e['title']}")
    rows.append({"query": q, "predicted": pc, "status": r["status"], "entities": json.dumps(r.get("entities", {})),
                 "top1": top.get("id", ""), "top1_title": top.get("title", ""), "top1_score": top.get("score", ""),
                 "top1_failure_code": top.get("failure_code", "")})
with open("retrieval_test_log.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
