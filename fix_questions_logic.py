import json
import glob
import re
import random

def generate_smart_distractor(correct_num, used_nums):
    """توليد رقم محير بناءً على نوع وقيمة الرقم الأصلي"""
    attempts = 0
    while attempts < 20:
        # 1. لو الرقم سنة (بين 1000 و 2100)
        if 1000 <= correct_num <= 2100:
            deviation = random.randint(2, 25)
        # 2. لو الرقم صغير جداً (أقل من 10)
        elif correct_num < 10:
            deviation = random.randint(1, 3)
        # 3. لو الرقم متوسط (10 لـ 100)
        elif correct_num < 100:
            deviation = random.randint(5, 15)
        # 4. لو الرقم كبير (أكبر من 100)
        else:
            # انحراف بنسبة 5% إلى 15%
            deviation = max(1, int(correct_num * random.uniform(0.05, 0.15)))
        
        new_val = correct_num + random.choice([1, -1]) * deviation
        
        if new_val >= 0 and new_val not in used_nums:
            return new_val
        attempts += 1
    return correct_num + random.randint(1, 10)

def process_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except: return 0

    if not isinstance(data, dict) or 'questions' not in data: return 0

    updated_in_file = 0
    for i, question in enumerate(data['questions']):
        if question.get('type') in ['seen_bet', 'seen_bot']:
            options = question.get('options', [])
            correct_idx = question.get('correct_answer')
            
            if correct_idx is not None and correct_idx < len(options):
                correct_text = str(options[correct_idx])
                # استخراج أول رقم يظهر في الإجابة الصحيحة
                num_match = re.search(r'(\d+)', correct_text)
                
                if num_match:
                    correct_num = int(num_match.group(1))
                    unit = correct_text.replace(str(correct_num), "") # حفظ التمييز (متراً، هدف، الخ)
                    
                    used_nums = {correct_num}
                    new_options = list(options)
                    
                    for idx in range(len(options)):
                        if idx != correct_idx:
                            new_num = generate_smart_distractor(correct_num, used_nums)
                            used_nums.add(new_num)
                            # دمج الرقم الجديد مع التمييز الأصلي
                            new_options[idx] = f"{new_num}{unit}"
                    
                    data['questions'][i]['options'] = new_options
                    updated_in_file += 1

    if updated_in_file > 0:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    return updated_in_file

print("--- Starting Logical Trivia Fixer for Seen-Game ---")
json_files = glob.glob('**/*.json', recursive=True)
total_updated = 0

for file_path in json_files:
    count = process_file(file_path)
    if count > 0:
        print(f"Updated {count} questions in: {file_path}")
        total_updated += count

print(f"\n--- Done! Total Questions Fixed: {total_updated} ---")
