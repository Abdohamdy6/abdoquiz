import json
import os
import glob
import time
from groq import Groq

# API Key مدمج
client = Groq(
    api_key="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",
)

def fix_numerical_options(question_data, retry_count=0):
    english_prompt = f"""
    You are a trivia expert. Modify 'wrong options' in the provided JSON to be numerically close to the 'correct_answer'.
    
    RULES:
    1. Numerical Proximity: Make wrong options very close and confusing (e.g., if correct is 320, use [310, 330, 315, 320]).
    2. Maintain Context: Keep units/suffixes (e.g., "50 meters" -> "55 meters").
    3. STRICT: Do NOT change the index of the correct answer.
    4. Randomize: Do NOT sort options; keep them in their original slots.
    5. Output: Return ONLY raw JSON. No markdown, no preamble.

    DATA:
    {json.dumps(question_data, ensure_ascii=False)}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": english_prompt}],
            model="llama-3.3-70b-versatile",
            temperature=0.1, 
        )
        response_text = chat_completion.choices[0].message.content.strip()
        clean_json = response_text.removeprefix('```json').removesuffix('```').strip()
        return json.loads(clean_json)
    except Exception as e:
        if "429" in str(e):
            time.sleep(10)
            return fix_numerical_options(question_data, retry_count + 1)
        return question_data

print("--- Fast AI Trivia Fixer Started ---")

# 1. جمع كل ملفات الـ JSON
json_files = glob.glob('**/*.json', recursive=True)

# 2. جولة سريعة لعد الأسئلة المستهدفة فقط
total_to_process = 0
files_data = []

print("Counting total questions to process...")
for file_path in json_files:
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = json.load(f)
            if isinstance(content, dict) and 'questions' in content:
                # فلترة الأسئلة اللي فيها أرقام ومن النوع المطلوب
                count_in_file = sum(1 for q in content['questions'] 
                                   if q.get('type') in ['seen_bet', 'seen_bot'] 
                                   and any(char.isdigit() for char in " ".join(str(o) for o in q.get('options', []))))
                total_to_process += count_in_file
                files_data.append({'path': file_path, 'data': content})
    except: continue

print(f"Total questions found to update: {total_to_process}")
print("Starting processing...\n")

# 3. البدء في المعالجة مع العداد
processed_count = 0
for entry in files_data:
    file_path = entry['path']
    data = entry['data']
    file_modified = False
    
    for i, question in enumerate(data['questions']):
        if question.get('type') in ['seen_bet', 'seen_bot']:
            options_str = " ".join(str(o) for o in question.get('options', []))
            
            if any(char.isdigit() for char in options_str):
                processed_count += 1
                # إظهار التقدم في جيت هاب
                print(f"[{processed_count}/{total_to_process}] Updating: {question['q'][:40]}...")
                
                data['questions'][i] = fix_numerical_options(question)
                file_modified = True
                
                # انتظار بسيط جداً للثبات
                time.sleep(0.4) 
                
    if file_modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\n--- Done! Processed {processed_count} questions successfully ---")
