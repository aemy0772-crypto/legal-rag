# Egyptian Labor Law Assistant | مساعد قانون العمل المصري

An Arabic RAG assistant for Egyptian Labor Law No. 14 of 2025. Ask in Egyptian Arabic and get an answer based on the law's articles, with article numbers.

مساعد بيجاوب على أسئلة قانون العمل المصري رقم 14 لسنة 2025 برقم المادة، ويقول "مش لاقيها" لو المواد اللي لقاها مفيهاش إجابة.

## How it works
1. The Official Gazette text is split into 298 articles (`articles.json`).
2. The question is rewritten in Modern Standard Arabic (Gemini).
3. The 5 closest articles are retrieved with `intfloat/multilingual-e5-base` embeddings.
4. Gemini answers from those articles only.

BM25 (`search.py`) and hybrid search (`hybrid.py`) were also tried.

## Run (Windows)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
$env:GEMINI_API_KEY="your-key"
python gui.py          # desktop app
streamlit run app.py   # web app
```

## Limitations
- Covers the numbered articles (1-298) of the law only, not the 13 enactment articles, later decrees or other laws.
- The text was extracted from a PDF and may contain extraction errors.
- Retrieval and answers can be wrong. This is an educational project, not legal advice.
