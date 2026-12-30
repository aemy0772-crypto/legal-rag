import json
import os
import sys
import urllib.error
import urllib.request

from hybrid import by_number, semantic_search

URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"


def gemini(prompt):
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    headers = {"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]}
    request = urllib.request.Request(URL, data=body, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        if e.code in (429, 500, 503):
            raise
        sys.exit(e.read().decode("utf-8"))
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()


question = " ".join(sys.argv[1:])

import time


def gemini_retry(prompt, tries=3):
    for attempt in range(1, tries + 1):
        try:
            return gemini(prompt)
        except OSError:  # timeout أو مشكلة شبكة
            if attempt == tries:
                raise
            print(f"retry {attempt}...")
            time.sleep(5 * attempt)


formal = gemini_retry(
    "أعد صياغة السؤال التالي بالعربية الفصحى دون تغيير معناه، "
    "ودون إضافة أي افتراض غير موجود فيه. "
    f"اكتب السؤال فقط.\n\n{question}"
)

numbers = semantic_search(formal, 5)
context = "\n\n".join(f"مادة {n}:\n{by_number[n]['text']}" for n in numbers)

answer = gemini_retry(
    "أجب عن السؤال بالعامية المصرية اعتماداً على المواد التالية فقط، واذكر رقم المادة. "
    "لو الإجابة مش موجودة فيها قل إنك مش لاقيها.\n\n"
    f"{context}\n\nالسؤال: {question}"
)

with open("answer.txt", "w", encoding="utf-8") as f:
    f.write(f"السؤال: {question}\nالصياغة: {formal}\nالمواد: {numbers}\n\n{answer}\n")

print("done, open answer.txt")