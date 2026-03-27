import json
import os

QUESTIONS_DIR = 'questions'

def remove_proxy():
    modified_any = False
    for root, dirs, files in os.walk(QUESTIONS_DIR):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    try:
                        data = json.load(f)
                    except json.JSONDecodeError:
                        continue
                
                modified = False
                if "questions" in data:
                    for q in data["questions"]:
                        img_url = q.get("image", "")
                        # لو لقينا البروكسي، نمسحه ونرجع اللينك لأصله
                        if "wsrv.nl/?url=" in img_url:
                            q["image"] = img_url.replace("https://wsrv.nl/?url=", "")
                            modified = True
                
                if modified:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    print(f"✅ Reverted: {file}")
                    modified_any = True
                    
    if not modified_any:
        print("👍 All links are already raw and clean!")

remove_proxy()
