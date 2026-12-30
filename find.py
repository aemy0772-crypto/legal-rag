import json
import sys

word = " ".join(sys.argv[1:])

with open("articles.json", encoding="utf-8-sig") as f:
    articles = json.load(f)

matches = [a for a in articles if word in a["text"]]

with open("found.txt", "w", encoding="utf-8") as f:
    for a in matches:
        f.write(f"مادة {a['article']}\n{a['text']}\n\n")

print(len(matches), "matches, open found.txt")