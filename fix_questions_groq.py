import json
import os
import glob
from groq import Groq

client = Groq(
    api_key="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",
)

def fix_numerical_options(question_data):
    prompt = f"""
    أنت خبير في تصميم أسئلة المسابقات. لديك سؤال مسابقة واختياراته التي تحتوي على أرقام.
    مهمتك هي تعديل 'الاختيارات الخاطئة' فقط لتكون مربكة وصعبة التخمين بالاستبعاد.

    شروط التعديل:
    - اجعل الأرقام الخاطئة قريبة جداً ومربكة مقارنة بالإجابة الصحيحة.
    - 🔴 هام جداً: إذا كانت الاختيارات تحتوي على نصوص أو وحدات قياس بجوار الرقم (مثل "50 متراً" أو "3 أهداف")، يجب عليك الحفاظ على هذا النص في الاختيارات الجديدة وتعديل الرقم فقط.
    - ممنوع منعاً باتاً تغيير ترتيب الإجابة الصحيحة. يجب أن تبقى في نفس الـ index الخاص بها.
    - لا تقم بترتيب الاختيارات تصاعدياً أو تنازلياً، استبدل الاختيارات الخاطئة في مكانها فقط.
    - أعد الـ JSON فقط بدون أي نص إضافي، بدون Markdown tags، وبدون مقدمات.
    
    السؤال الحالي: 
    {json.dumps(question_data, ensure_ascii=False)}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b",
            temperature=0.2, 
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        clean_json = response_text.removeprefix('```json').removesuffix('```').strip()
        return json.loads(clean_json)
    except Exception as e:
        print(f"Error processing question: {question_data.get('q', 'Unknown')} - Error: {e}")
        return question_data

print("Searching for JSON files...")
# جلب كل ملفات الجيسون في الريبو (حتى اللي جوه فولدرات)
json_files = glob.glob('**/*.json', recursive=True)

if not json_files:
    print("No JSON files found in the repository!")
    exit(0)

for file_path in json_files:
    print(f"\nScanning file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
    except Exception as e:
        print(f"Skipping file {file_path} (Not a valid JSON) - Error: {e}")
        continue
    
    # التأكد إن الملف فيه الهيكل بتاع الأسئلة
    if not isinstance(data, dict) or 'questions' not in data:
        print(f"Skipping {file_path} - No 'questions' array found.")
        continue
        
    file_modified = False
    
    for i, question in enumerate(data['questions']):
        # دعم الاسمين سواء seen_bet أو seen_bot
        if question.get('type') in ['seen_bet', 'seen_bot']:
            options_string = " ".join(str(opt) for opt in question.get('options', []))
            
            if any(char.isdigit() for char in options_string):
                print(f" -> Fixing numerical options for: {question['q']}")
                data['questions'][i] = fix_numerical_options(question)
                file_modified = True
            else:
                print(f" -> Skipping text-based options for: {question['q']}")
                
    if file_modified:
        print(f"Saving updates to {file_path}...")
        with open(file_path, 'w', encoding='utf-8') as file:
            json.dump(data, file, ensure_ascii=False, indent=2)

print("\nDone scanning and updating all files!")
