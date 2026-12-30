import json

from hybrid import fuse, semantic_search
from search import search

with open("eval.json", encoding="utf-8-sig") as f:
    data = json.load(f)

# نحسب نتايج كل سؤال مرة واحدة بس
runs = [
    (
        [a["article"] for a, _ in search(item["question"], k=20)],
        semantic_search(item["question"]),
        set(item["relevant"]),
    )
    for item in data
]

for rrf_k in (10, 60):
    for w in (0, 0.1, 0.3, 0.5, 1.0):
        hits, rr = 0, 0.0
        for keyword, meaning, relevant in runs:
            top = fuse(keyword, meaning, w, rrf_k)[:20]
            first = next((i for i, n in enumerate(top, 1) if n in relevant), None)
            if first:
                hits += first <= 5
                rr += 1 / first
        print(f"k={rrf_k:<3} w_bm25={w:<4} Hit@5={hits/len(runs):.2f}  MRR@20={rr/len(runs):.2f}")