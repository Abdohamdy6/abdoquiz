import json
import os
import cloudinary
import cloudinary.uploader

# بيانات حسابك
cloudinary.config( 
  cloud_name = "dorellxj8", 
  api_key = "589819456237323", 
  api_secret = "3nwOHLFQmDs1todFJaSAuzkDras" 
)

QUESTIONS_DIR = 'questions'

def start_migration():
    print("🚀 بدأت عملية النقل لـ Cloudinary...")
    files_updated_count = 0
    
    for root, dirs, files in os.walk(QUESTIONS_DIR):
        for file in files:
            if not file.endswith('.json'):
                continue
            
            file_path = os.path.join(root, file)
            with open(file_path, 'r', encoding='utf-8') as f:
                try:
                    data = json.load(f)
                except:
                    continue

            modified = False
            if "questions" in data:
                for q in data["questions"]:
                    img_url = q.get("image", "")
                    
                    # نرفع فقط لو اللينك من imgbb أو بروكسي، ومش مرفوع قبل كدا لـ cloudinary
                    if img_url and ('ibb.co' in img_url or 'wsrv.nl' in img_url) and 'res.cloudinary.com' not in img_url:
                        actual_url = img_url.replace("https://wsrv.nl/?url=", "")
                        try:
                            print(f"⏳ جاري رفع صورة من {file}: {actual_url}")
                            res = cloudinary.uploader.upload(actual_url)
                            q["image"] = res.get("secure_url")
                            modified = True
                            print(f"✅ تم الرفع: {q['image']}")
                        except Exception as e:
                            print(f"⚠️ فشل في رفع {actual_url}: {e}")

            if modified:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                files_updated_count += 1
                print(f"🔄 تم تحديث ملف: {file}")

    print(f"\n🎉 تم الانتهاء! عدد الملفات التي تم تحديثها: {files_updated_count}")

if __name__ == "__main__":
    start_migration()
