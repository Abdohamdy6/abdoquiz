import json
import os
import glob
import time
from groq import Groq

# الـ API Key والموديل الجديد السريع
client = Groq(api_key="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")
MODEL_NAME = "llama-3.1-8b-instant"

def fix_numerical_options(question_data):
    # برومبت إنجليزي مكثف لتقليل استهلاك التوكنز (TPM)
    prompt = f"""
    Task: Modify 'wrong options' in JSON to be numerically close to 'correct_answer'.
    Rules:
    1. Proximity: Make wrong numbers very close (e.g., if correct is 320, use [310, 340, 315, 320]).
    2. Units: Keep any text/units (e.g., "50 meters" -> "55 meters").
    3. Index: NEVER change 'correct_answer' index.
    4. Format: Return ONLY raw JSON. No markdown.
    
    Data: {json.dumps(question_data, ensure_ascii=False)}
    """
    
    try:
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=MODEL_NAME,
            temperature=0.1,
        )
        res_text = response.choices[0].message.content.strip()
        clean_json = res_text.removeprefix('```json').removesuffix('```').strip()
        return json.loads(clean_json)
    except Exception as e:
        if "429" in str(e):
            print("Rate limit hit! Waiting 10s...")
            time.sleep(10)
            return fix_numerical_options(question_data)
        return question_data

print("--- Seen-Game AI Fixer: Turbo Mode ---")

# 1. تجميع الأسئلة والعد
json_files = glob.glob('**/*.json', recursive=True)
tasks = []
for path in json_files:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = json.load(f)
            if isinstance(content, dict) and 'questions' in content:
                for i, q in enumerate(content['questions']):
                    if q.get('type') in ['seen_bet', 'seen_bot']:
                        opts_str = " ".join(str(o) for o in q.get('options', []))
                        if any(c.isdigit() for c in opts_str):
                            tasks.append({'path': path, 'index': i, 'question': q})
    except: continue

total = len(tasks)
print(f"Found {total} questions to process.")

# 2. المعالجة السريعة
processed = 0
current_file = ""
file_data = {}

for task in tasks:
    processed += 1
    if task['path'] != current_file:
        # حفظ الملف السابق لو اتعدل
        if current_file and file_data:
            with open(current_file, 'w', encoding='utf-8') as f:
                json.dump(file_data, f, ensure_ascii=False, indent=2)
        
        current_file = task['path']
        with open(current_file, 'r', encoding='utf-8') as f:
            file_data = json.load(f)

    print(f"[{processed}/{total}] Fixing: {task['question']['q'][:30]}...")
    file_data['questions'][task['index']] = fix_numerical_options(task['question'])
    
    # انتظار بسيط (0.15 ثانية) عشان نفضل بأمان تحت الـ TPM والـ RPM
    time.sleep(0.15) 

# حفظ آخر ملف
if current_file:
    with open(current_file, 'w', encoding='utf-8') as f:
        json.dump(file_data, f, ensure_ascii=False, indent=2)

print(f"\n--- Success! Finished {processed} questions. ---")
