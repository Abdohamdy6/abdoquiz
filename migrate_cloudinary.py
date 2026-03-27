import json
import os
import cloudinary
import cloudinary.uploader

# سحب المفاتيح السرية من بيئة جيت هاب
cloudinary.config( 
  cloud_name = os.environ.get("CLOUD_NAME"), 
  api_key = os.environ.get("API_KEY"), 
  api_secret = os.environ.get("API_SECRET") 
)

QUESTIONS_DIR = 'questions'

def migrate_images_to_cloudinary():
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
                        
                        # لو الصورة لينك خارجي (زي imgbb) ومش تبع cloudinary أصلاً
                        if img_url.startswith('http') and 'res.cloudinary.com' not in img_url:
                            # تنظيف البروكسي القديم لو موجود
                            actual_url = img_url.replace("https://wsrv.nl/?url=", "") if "wsrv.nl/?url=" in img_url else img_url
                            
                            try:
                                print(f"⏳ جاري رفع الصورة: {actual_url}")
                                response = cloudinary.uploader.upload(actual_url)
                                new_secure_url = response.get("secure_url")
                                
                                q["image"] = new_secure_url
                                modified = True
                                print(f"✅ تم التحديث لـ: {new_secure_url}")
                            except Exception as e:
                                print(f"⚠️ فشل رفع الصورة {actual_url}: {e}")
                
                if modified:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, ensure_ascii=False, indent=2)
                    print(f"🔄 تم حفظ التعديلات في ملف: {file}")
                    modified_any = True

    if not modified_any:
        print("👍 مفيش صور محتاجة تتنقل، كله تمام!")

migrate_images_to_cloudinary()
