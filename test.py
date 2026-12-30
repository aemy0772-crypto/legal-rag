import json

with open("articles.json", encoding="utf-8") as f:
    articles = json.load(f)

print(len(articles))
with open("out.txt", "w", encoding="utf-8") as f:
    f.write(articles[123]["text"])