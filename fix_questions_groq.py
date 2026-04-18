import json
import os
import glob
import time
from groq import Groq

# إعداد العميل والمفتاح مدمج مباشرة
client = Groq(
    api_key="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",
)

def fix_numerical_options(question_data):
    # البرومبت التفصيلي الكامل مع الأمثلة والقيود
    prompt = f"""
    أنت خبير محترف في تصميم أسئلة المسابقات الرياضية والترفيهية لبرنامج "Seen-Game".
    لديك سؤال مسابقة واختياراته التي تحتوي على أرقام (سواء أرقام صافية أو أرقام معها وحدات قياس).
    
    مهمتك الأساسية: تعديل 'الاختيارات الخاطئة' فقط لتكون قريبة جداً ومحيرة وصعبة التخمين.

    القواعد الذهبية للتعديل:
    1. **استراتيجية التقارب الرقمي**: اجعل الأرقام الخاطئة قريبة جداً ومربكة للإجابة الصحيحة.
       - مثال: إذا كانت الإجابة الصحيحة هي 320 والاختيارات الحالية [600, 500, 400, 320].
       - التعديل المطلوب: اجعلها مثلاً [310, 340, 350, 320] أو [325, 315, 330, 320].
    
    2. **الحفاظ على السياق (التمييز)**: إذا كان الرقم معه نص (مثل "50 متراً"، "3 أهداف"، "عام 1994")، يجب الحفاظ على الكلمة كما هي وتغيير الرقم فقط.
       - مثال: "60 متراً" -> تصبح "55 متراً" أو "65 متراً".
    
    3. **منع تغيير الترتيب (Index)**: ممنوع منعاً باتاً تغيير مكان الإجابة الصحيحة في المصفوفة. يجب أن تبقى في نفس الـ index الخاص بها تماماً.
    
    4. **عشوائية التوزيع**: لا تقم بترتيب الأرقام تصاعدياً أو تنازلياً؛ استبدل كل رقم خاطئ في مكانه الأصلي فقط.
    
    5. **شكل المخرجات**: أعد لي كائن الـ JSON للسؤال فقط، بدون أي مقدمات، وبدون Markdown (لا تضع ```json).

    السؤال المراد تعديله: 
    {json.dumps(question_data, ensure_ascii=False)}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="openai/gpt-oss-120b",
            temperature=0.2, 
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        # تنظيف أي زيادات قد تظهر من الموديل
        clean_json = response_text.removeprefix('```json').removesuffix('```').strip()
        return json.loads(clean_json)
    
    except Exception as e:
        # التعامل الذكي مع الـ Rate Limit (429)
        if "429" in str(e):
            print("Rate limit reached! Waiting 15 seconds before retry...")
            time.sleep(15)
            return fix_numerical_options(question_data)
        print(f"Error in question '{question_data.get('q', 'N/A')}': {e}")
        return question_data

print("--- Starting AI Trivia Fixer ---")
# البحث في كل ملفات الـ JSON داخل الريبو
json_files = glob.glob('**/*.json', recursive=True)

for file_path in json_files:
    print(f"\nProcessing file: {file_path}")
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        continue
    
    if not isinstance(data, dict) or 'questions' not in data:
        continue
        
    file_modified = False
    for i, question in enumerate(data['questions']):
        # استهداف الأنواع المطلوبة
        if question.get('type') in ['seen_bet', 'seen_bot']:
            options = question.get('options', [])
            options_str = " ".join(str(o) for o in options)
            
            # التأكد إن السؤال فيه أرقام قبل استهلاك الـ API
            if any(char.isdigit() for char in options_str):
                print(f" -> Updating Question: {question['q'][:50]}...")
                data['questions'][i] = fix_numerical_options(question)
                file_modified = True
                # انتظار ثانيتين لتجنب الـ Rate Limit العادي
                time.sleep(2)
            else:
                print(f" -> Skipping (Text only): {question['q'][:50]}...")
                
    if file_modified:
        print(f"Successfully updated {file_path}")
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

print("\n--- All Files Processed Successfully! ---")
