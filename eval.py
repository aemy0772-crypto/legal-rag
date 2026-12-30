import json

from hybrid import hybrid_search, semantic_search
from search import search

METHODS = {
    "BM25": lambda q: [a["article"] for a, _ in search(q, k=20)],
    "Meaning": lambda q: semantic_search(q, k=20),
    "Hybrid": lambda q: hybrid_search(q, k=20),
}

with open("eval.json", encoding="utf-8-sig") as f:
    tests = json.load(f)

with open("out_eval.txt", "w", encoding="utf-8") as out:
    for name, method in METHODS.items():
        hits, rr_total, misses = 0, 0.0, []
        for t in tests:
            ranking = method(t["question"])
            relevant = set(t["relevant"])
            # ترتيب أول مادة صح، أو None لو مش موجودة في أول 20
            first = next((i for i, n in enumerate(ranking, 1) if n in relevant), None)
            if first:
                rr_total += 1 / first
            if first and first <= 5:
                hits += 1
            else:
                misses.append(t["question"])

        out.write(f"{name}: Hit@5 = {hits / len(tests):.2f}  MRR@20 = {rr_total / len(tests):.2f}\n")
        for q in misses:
            out.write(f"   miss: {q}\n")

print("done, open out_eval.txt")