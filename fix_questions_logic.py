import json
import glob
import re
import random

def generate_smart_distractor(correct_num, used_nums, is_percentage=False):
    """توليد رقم سليم لتعويض الرقم البايظ فقط"""
    attempts = 0
    while attempts < 50:
        if 1000 <= correct_num <= 2100: deviation = random.randint(2, 15)
        elif correct_num <= 5: deviation = random.randint(1, 3)
        elif correct_num <= 50: deviation = random.randint(2, 10)
        else: deviation = max(1, int(correct_num * random.uniform(0.05, 0.15)))
        
        op = random.choice([1, -1])
        new_val = correct_num + (op * deviation)
        
        if new_val < 0: new_val = correct_num + deviation
        # حماية مشددة للنسب المئوية
        if is_percentage and new_val > 100: new_val = correct_num - deviation
        if is_percentage and new_val < 0: new_val = max(0, correct_num - int(deviation/2))
        if correct_num > 3 and new_val == 0: new_val = correct_num + random.randint(1, 4)
        
        if new_val != correct_num and new_val not in used_nums and new_val > 0 and not (is_percentage and new_val > 100):
            return new_val
        attempts += 1
        
    fallback = correct_num + len(used_nums) + 1
    if is_percentage and fallback > 100: fallback = max(0, correct_num - len(used_nums) - 1)
    return fallback

def is_invalid(num, correct_num, is_percentage):
    """شروط تحديد إذا كان الاختيار بايظ"""
    if num < 0: return True # لو بالسالب
    if is_percentage and num > 100: return True # لو نسبة معدية 100 (الشرط الأساسي بتاعنا)
    if correct_num > 3 and num == 0: return True # لو صفر والإجابة الصح رقم كبير
    return False

def process_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except: return 0

    if not isinstance(data, dict) or 'questions' not in data: return 0

    repaired_count = 0
    for i, question in enumerate(data['questions']):
        if question.get('type') in ['seen_bet', 'seen_bot']:
            options = question.get('options', [])
            correct_idx = question.get('correct_answer')
            
            if correct_idx is not None and correct_idx < len(options):
                correct_text = str(options[correct_idx])
                correct_match = re.search(r'(\d+)', correct_text)
                
                if correct_match:
                    correct_num = int(correct_match.group(1))
                    
                    # الفلتر الجديد بيتعرف على كل أشكال النسبة المئوية
                    is_percentage = any(sign in correct_text for sign in ["%", "٪", "مائة", "مئة", "في الميه", "في المية"])
                    
                    # لو الإجابة الصح مفيهاش علامة، بس سؤال نفسه بيسأل عن نسبة
                    if not is_percentage and any(sign in question.get('q', '') for sign in ["نسبة", "%", "٪"]):
                        is_percentage = True
                        
                    used_nums = {correct_num}
                    parsed_options = [] 
                    
                    for idx, opt in enumerate(options):
                        if idx == correct_idx:
                            parsed_options.append((idx, correct_num, opt, True))
                            continue
                            
                        opt_text = str(opt)
                        opt_match = re.search(r'(-?\d+)', opt_text) 
                        if opt_match:
                            opt_num = int(opt_match.group(1))
                            if is_invalid(opt_num, correct_num, is_percentage) or opt_num in used_nums:
                                parsed_options.append((idx, opt_num, opt_text, False)) 
                            else:
                                used_nums.add(opt_num)
                                parsed_options.append((idx, opt_num, opt_text, True))
                        else:
                            parsed_options.append((idx, None, opt_text, False))

                    new_options = list(options)
                    question_modified = False
                    
                    for idx, opt_num, opt_text, is_valid in parsed_options:
                        if not is_valid: 
                            new_num = generate_smart_distractor(correct_num, used_nums, is_percentage)
                            used_nums.add(new_num)
                            
                            if opt_num is not None:
                                new_options[idx] = opt_text.replace(str(opt_num), str(new_num), 1)
                            else:
                                new_options[idx] = correct_text.replace(str(correct_num), str(new_num), 1)
                                
                            question_modified = True
                    
                    if question_modified:
                        data['questions'][i]['options'] = new_options
                        repaired_count += 1

    if repaired_count > 0:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    return repaired_count

print("--- Starting Advanced Inspector Script (Over 100% Fix) ---")
json_files = glob.glob('**/*.json', recursive=True)
total_repaired = 0

for file_path in json_files:
    count = process_file(file_path)
    if count > 0:
        print(f"Repaired {count} buggy percentages/numbers in: {file_path}")
        total_repaired += count

print(f"\n--- Done! Total files cleaned up: {total_repaired} ---")
