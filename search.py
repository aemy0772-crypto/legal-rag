import json
import re
from collections import Counter

from rank_bm25 import BM25Okapi

with open("articles.json", encoding="utf-8") as f:
    articles = json.load(f)

# 1) تنظيف الكلمات المقطوعة: نلزق الحرف المفصول لو الكلمة الناتجة موجودة في القانون
vocab = Counter(w for a in articles for w in re.findall(r"[\u0621-\u0652]+", a["text"]))


def fix_split_words(text):
    def join(m):
        word = m[1] + m[2]
        return word if vocab[word] >= 2 else m[0]

    return re.sub(r"([\u0621-\u0652]+) (لاً|[اىعنةيدر])(?![\u0621-\u0652])", join, text)


# 2) توحيد شكل الكلمات قبل البحث
STOP = set("في من على الى عن او ان ما لا هو هي ده دي ايه لو انا هل كام كل هذا هذه التي الذي القانون".split())


def tokenize(text):
    text = re.sub(r"[\u064B-\u0652]", "", text)
    text = re.sub("[أإآ]", "ا", text).replace("ى", "ي").replace("ة", "ه")
    tokens = []
    for w in re.findall(r"[\u0621-\u064A]+", text):
        if w.replace("ي", "ى") in STOP or w in STOP:
            continue
        w = re.sub(r"^(وال|بال|كال|فال|ال|لل)(?=.{2,})", "", w)
        tokens.append(w)
    return tokens


for a in articles:
    a["text"] = fix_split_words(a["text"])

bm25 = BM25Okapi([tokenize(f"{a['chapter']} {a['text']}") for a in articles])


def search(question, k=5):
    scores = bm25.get_scores(tokenize(question))
    best = sorted(range(len(articles)), key=lambda i: scores[i], reverse=True)[:k]
    return [(articles[i], scores[i]) for i in best if scores[i] > 0]


if __name__ == "__main__":
    questions = [
        "الإجازة السنوية كام يوم؟",
        "ليا كام يوم اجازة في السنة؟",
        "إجازة الوضع للعاملة",
        "مدة فترة الاختبار",
        "صاحب الشغل ينفع يرفدني؟",
    ]
    with open("out.txt", "w", encoding="utf-8") as f:
        for q in questions:
            f.write(f"السؤال: {q}\n")
            for a, score in search(q):
                f.write(f"  مادة {a['article']} ({score:.1f}): {a['text'][:150]}\n".replace("\n-", " -"))
            f.write("\n")
    print("done, open out.txt")
