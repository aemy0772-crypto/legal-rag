import sys

from search import articles

wanted = {int(x) for x in sys.argv[1:]}

with open("out_article.txt", "w", encoding="utf-8") as f:
    for a in articles:
        if a["article"] in wanted:
            f.write(f"المادة {a['article']} - {a['chapter']}\n{a['text']}\n\n")