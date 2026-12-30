import json
import os
import queue
import re
import sys
import textwrap
import threading
import time
import tkinter as tk
import urllib.request
from tkinter import scrolledtext

# pythonw مفيهوش Terminal، فبنوجّه الرسائل لمكان فاضي عشان المكتبات متقعش
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)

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
        except OSError as e:
            if attempt == tries or getattr(e, "code", None) in (400, 401, 403, 404):
                raise
            time.sleep(5 * attempt)


def read_key():
    key = os.environ.get("GEMINI_API_KEY", "")
    if not key and os.path.exists("key.txt"):
        with open("key.txt", encoding="utf-8-sig") as f:
            key = f.read()
    return key.strip()


def clean(text):
    """يصلّح رموز التشكيل اللي باظت من الـ PDF، ويلم السطور المقطوعة."""
    text = re.sub("\ue823 ?ا", "\u064bا", text)          # تنوين فتح: يومًا
    text = text.replace("\ue823", "\u064b").replace("\ue821", "\u064f").replace("\ue825", "\u0651")
    text = re.sub(r"\n(?!-[٠-٩])", " ", text)              # سطر جديد بس قبل البنود
    text = re.sub(r"(?m)^-([٠-٩]+)", r"\1)", text)
    return re.sub(r" +([،.:])", r"\1", text)


search = {}            # بيتملي بعد تحميل الموديل
results = queue.Queue()  # الـ threads بترد من خلاله على الشاشة


def load_model():
    try:
        import hybrid

        search["semantic"] = hybrid.semantic_search
        search["by_number"] = hybrid.by_number
        results.put(("ready", ""))
    except Exception as e:
        results.put(("load_error", f"مشكلة في تحميل الموديل:\n{e}"))


def answer_question(question, key):
    try:
        formal = gemini(
            "أعد صياغة السؤال التالي بالعربية الفصحى دون تغيير معناه، "
            f"ودون إضافة أي افتراض غير موجود فيه. اكتب السؤال فقط.\n\n{question}",
            key,
        )
        numbers = search["semantic"](formal, 5)
        context = "\n\n".join(f"مادة {n}:\n{clean(search['by_number'][n]['text'])}" for n in numbers)
        answer = gemini(
            "أجب عن السؤال بالعامية المصرية اعتماداً على المواد التالية فقط، واذكر رقم المادة. "
            "لا تحذف أي شرط أو استثناء يخص الإجابة. اكتب نصاً عادياً بدون علامات Markdown. "
            "لو الإجابة مش موجودة فيها قل إنك مش لاقيها.\n\n"
            f"{context}\n\nالسؤال: {question}",
            key,
        )
        answer = answer.replace("**", "")
        results.put(("answer", f"{answer}\n\n──────── المواد اللي اتبحث فيها ────────\n\n{context}"))
    except Exception as e:
        results.put(("answer", f"حصلت مشكلة، جرب تاني.\n{e}"))


window = tk.Tk()
window.title("مساعد قانون العمل المصري")
window.geometry("900x700")
window.configure(bg="#0f2a43")

tk.Label(window, text="⚖️ مساعد قانون العمل المصري", font=("Segoe UI", 22, "bold"),
         bg="#0f2a43", fg="white").pack(pady=(20, 0))
tk.Label(window, text="قانون 14 لسنة 2025 · أداة تعليمية وليست استشارة قانونية",
         font=("Segoe UI", 11), bg="#0f2a43", fg="#e8d9a0").pack(pady=(0, 15))

key_entry = None
if not read_key():
    tk.Label(window, text="Gemini API Key", bg="#0f2a43", fg="white").pack()
    key_entry = tk.Entry(window, show="•", width=60)
    key_entry.pack(pady=(0, 10))

entry = tk.Entry(window, font=("Segoe UI", 15), justify="right")
entry.pack(fill="x", padx=30, ipady=6)


shown = {"text": ""}


def wrap(text, width):
    # بنقسم السطور بعدد الحروف، لأن Tkinter بيلخبط ترتيب العربي لما يلف السطر الطويل
    lines = []
    for paragraph in text.split("\n"):
        lines.extend(textwrap.wrap(paragraph, width) or [""])
    # علامة RLM بتخلي النقط والأقواس في مكانها الصح
    return "\n".join(f"\u200f{line}\u200f" for line in lines)


def render(event=None):
    # تقريباً 15 بيكسل للحرف، عشان السطر دايماً يبقى أقصر من الخانة
    width = max(box.winfo_width() // 15, 40)
    box.config(state="normal")
    box.delete("1.0", "end")
    box.insert("end", wrap(shown["text"], width), "rtl")
    box.config(state="disabled")


def show(text):
    shown["text"] = text
    render()


def ask(event=None):
    question = entry.get().strip()
    key = read_key() or (key_entry.get().strip() if key_entry else "")
    if str(button["state"]) == "disabled" or not question:
        return
    if not key:
        show("اكتب المفتاح الأول.")
        return
    button.config(state="disabled", text="بدوّر في القانون...")
    threading.Thread(target=answer_question, args=(question, key), daemon=True).start()


button = tk.Button(window, text="جاري التحميل...", font=("Segoe UI", 13, "bold"),
                   bg="#c9a227", state="disabled", command=ask)
button.pack(pady=12, ipadx=30)
entry.bind("<Return>", ask)

box = scrolledtext.ScrolledText(window, font=("Segoe UI", 13), wrap="word", padx=15, pady=10)
box.pack(fill="both", expand=True, padx=30, pady=(0, 20))
box.tag_configure("rtl", justify="right")
box.bind("<Configure>", render)
show("استنى لحد ما الموديل يحمّل (دقيقة أو اتنين أول مرة).")


def check_results():
    while not results.empty():
        kind, text = results.get()
        if kind == "ready":
            button.config(state="normal", text="اسأل")
            show("جاهز. اكتب سؤالك ودوس Enter.")
        elif kind == "load_error":
            show(text)
        else:
            button.config(state="normal", text="اسأل")
            show(text)
    window.after(200, check_results)


threading.Thread(target=load_model, daemon=True).start()
check_results()
window.mainloop()
