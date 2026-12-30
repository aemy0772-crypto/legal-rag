import json

from hybrid import semantic_search

with open("eval.json", encoding="utf-8-sig") as f:
    data = json.load(f)

with open("found.txt", "w", encoding="utf-8") as f:
    for item in data:
        top = semantic_search(item["question"], 20)
        rank = next((i for i, n in enumerate(top, 1) if n in item["relevant"]), None)
        f.write(f"{item['question']}\n")
        f.write(f"  rank: {rank}  correct: {item['relevant']}  top5: {top[:5]}\n\n")

print("done, open found.txt")