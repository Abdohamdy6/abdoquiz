import json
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
    - 🔴 هام جداً: إذا كانت الاختيارات تحتوي على نصوص أو وحدات قياس بجوار الرقم (مثل "50 متراً" أو "3 أهداف")، يجب عليك الحفاظ على هذا النص في الاختيارات الجديدة وتعديل الرقم فقط (مثلاً لتصبح: "45 متراً"، "65 متراً").
    - ممنوع منعاً باتاً تغيير ترتيب الإجابة الصحيحة. يجب أن تبقى في نفس الـ index الخاص بها.
    - لا تقم بترتيب الاختيارات تصاعدياً أو تنازلياً، استبدل الاختيارات الخاطئة في مكانها فقط لتجنب إفساد اللعبة.
    - أعد الـ JSON فقط بدون أي نص إضافي، بدون Markdown tags، وبدون مقدمات.
    
    السؤال الحالي: 
    {json.dumps(question_data, ensure_ascii=False)}
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="openai/gpt-oss-120b",
            temperature=0.2, 
        )
        
        response_text = chat_completion.choices[0].message.content.strip()
        clean_json = response_text.removeprefix('```json').removesuffix('```').strip()
        
        return json.loads(clean_json)
    except Exception as e:
        print(f"Error processing question: {question_data.get('q', 'Unknown')} - Error: {e}")
        return question_data

print("Loading questions...")
try:
    with open('seen_bet_questions.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
except FileNotFoundError:
    print("Error: seen_bet_questions.json not found!")
    exit(1)

for i, question in enumerate(data['questions']):
    if question.get('type') == 'seen_bet':
        # الفلتر دا هيصطاد أي اختيارات فيها رقم، سواء رقم صافي أو رقم معاه كلام
        options_string = " ".join(str(opt) for opt in question.get('options', []))
        
        if any(char.isdigit() for char in options_string):
            print(f"Fixing numerical options for: {question['q']}")
            data['questions'][i] = fix_numerical_options(question)
        else:
            print(f"Skipping text-based options for: {question['q']}")

print("Saving updated questions directly to the same file...")
with open('seen_bet_questions.json', 'w', encoding='utf-8') as file:
    json.dump(data, file, ensure_ascii=False, indent=2)

print("Done!")
