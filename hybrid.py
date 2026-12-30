from sentence_transformers import SentenceTransformer

from search import articles, search

# أول تشغيل بينزّل الموديل (حوالي 1 جيجا)
model = SentenceTransformer("intfloat/multilingual-e5-base")

passages = [f"passage: {a['chapter']} {a['text']}" for a in articles]
vectors = model.encode(passages, normalize_embeddings=True, show_progress_bar=True)

by_number = {a["article"]: a for a in articles}


def semantic_search(question, k=20):
    q = model.encode(f"query: {question}", normalize_embeddings=True)
    scores = vectors @ q
    return [articles[i]["article"] for i in scores.argsort()[::-1][:k]]


def fuse(keyword, meaning, w_bm25=0.1, rrf_k=60):
    # Weighted Reciprocal Rank Fusion
    fused = {}
    for weight, ranking in ((w_bm25, keyword), (1.0, meaning)):
        for rank, number in enumerate(ranking, start=1):
            fused[number] = fused.get(number, 0) + weight / (rrf_k + rank)
    return sorted(fused, key=fused.get, reverse=True)


def hybrid_search(question, k=5, w_bm25=0.1, rrf_k=60):
    keyword = [a["article"] for a, _ in search(question, k=20)]
    meaning = semantic_search(question)
    return fuse(keyword, meaning, w_bm25, rrf_k)[:k]


if __name__ == "__main__":
    questions = [
        "الإجازة السنوية كام يوم؟",
        "ليا كام يوم اجازة في السنة؟",
        "إجازة الوضع للعاملة",
        "مدة فترة الاختبار",
        "صاحب الشغل ينفع يرفدني؟",
    ]
    with open("out_hybrid.txt", "w", encoding="utf-8") as f:
        for q in questions:
            f.write(f"السؤال: {q}\n")
            f.write(f"  BM25:   {[a['article'] for a, _ in search(q)]}\n")
            f.write(f"  Meaning:{semantic_search(q, 5)}\n")
            f.write(f"  Hybrid: {hybrid_search(q)}\n\n")
    print("done, open out_hybrid.txt")