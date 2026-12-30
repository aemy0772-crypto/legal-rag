import json
import os
import time
import urllib.request
from pathlib import Path

import streamlit as st

from hybrid import by_number, semantic_search

MODEL = "gemini-3.5-flash-lite"
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"


def gemini(prompt, key, tries=4):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": key}
    for attempt in range(1, tries + 1):
        try:
            request = urllib.request.Request(URL, data=body, headers=headers)
            with urllib.request.urlopen(request, timeout=120) as response:
                data = json.load(response)
            parts = data["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
        except OSError as e:  # مشكلة شبكة أو سيرفر
            if attempt == tries or getattr(e, "code", None) in (400, 401, 403, 404):
                raise
            time.sleep(5 * attempt)


st.set_page_config(page_title="مساعد قانون العمل", page_icon="⚖️", layout="centered")

st.markdown(
    """
<style>
.stApp {direction: rtl; text-align: right;}
.stApp ul, .stApp ol {padding-right: 1.5rem; padding-left: 0;}
.hero {
    background: linear-gradient(135deg, #0f2a43, #1f5673);
    border: 1px solid #c9a227; border-radius: 16px;
    padding: 28px; text-align: center; margin-bottom: 20px;
}
.hero h1 {color: #ffffff; margin: 0; padding: 0; font-size: 2rem;}
.hero p {color: #e8d9a0; margin: 8px 0 0;}
.stButton button {width: 100%; border-radius: 10px;}
.note {opacity: .7; font-size: .85rem; text-align: center; margin-top: 30px;}
</style>
<div class="hero">
    <h1>⚖️ مساعد قانون العمل المصري</h1>
    <p>قانون رقم 14 لسنة 2025 · الإجابة برقم المادة</p>
</div>
""",
    unsafe_allow_html=True,
)

# المفتاح: من متغير البيئة، أو من ملف key.txt جنب البرنامج، أو من الخانة
key_file = Path(__file__).with_name("key.txt")
key = os.environ.get("GEMINI_API_KEY")
if not key and key_file.exists():
    key = key_file.read_text(encoding="utf-8-sig").strip()
if not key:
    key = st.text_input("Gemini API Key", type="password")

examples = ["ليا كام يوم إجازة في السنة؟", "مدة فترة الاختبار كام؟", "إجازة الوضع كام شهر؟"]
for column, example in zip(st.columns(len(examples)), examples):
    if column.button(example):
        st.session_state.question = example

with st.form("ask"):
    question = st.text_input("اكتب سؤالك", key="question")
    submitted = st.form_submit_button("اسأل")

if submitted and question:
    if not key:
        st.warning("اكتب المفتاح الأول")
        st.stop()
    try:
        with st.spinner("بدوّر في القانون..."):
            formal = gemini(
                "أعد صياغة السؤال التالي بالعربية الفصحى دون تغيير معناه، "
                "ودون إضافة أي افتراض غير موجود فيه. "
                f"اكتب السؤال فقط.\n\n{question}",
                key,
            )
            numbers = semantic_search(formal, 5)
            context = "\n\n".join(f"مادة {n}:\n{by_number[n]['text']}" for n in numbers)
            answer = gemini(
                "أجب عن السؤال بالعامية المصرية اعتماداً على المواد التالية فقط، واذكر رقم المادة. "
                "لا تحذف أي شرط أو استثناء يخص الإجابة. "
                "لو الإجابة مش موجودة فيها قل إنك مش لاقيها.\n\n"
                f"{context}\n\nالسؤال: {question}",
                key,
            )
    except OSError as e:
        st.error(f"مقدرتش أوصل لـ Gemini، جرب تاني. ({e})")
        st.stop()

    with st.container(border=True):
        st.markdown(answer)
    st.subheader("المواد اللي اتبحث فيها")
    for n in numbers:
        with st.expander(f"مادة {n}"):
            st.text(by_number[n]["text"])

st.markdown('<div class="note">أداة تعليمية وليست استشارة قانونية.</div>', unsafe_allow_html=True)
