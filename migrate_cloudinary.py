import json
import os
import cloudinary
import cloudinary.uploader

# سحب المفاتيح مع مسح أي مسافات أو علامات تنصيص بالغلط
cloud_name = (os.environ.get("CLOUD_NAME") or "").strip().strip('"').strip("'")
api_key = (os.environ.get("API_KEY") or "").strip().strip('"').strip("'")
api_secret = (os.environ.get("API_SECRET") or "").strip().strip('"').strip("'")

if not cloud_name or not api_key or not api_secret:
    print("❌ خطأ: المفاتيح مش موجودة! تأكد إنك ضفت الـ Secrets في إعدادات جيت هاب.")
    exit(1)

cloudinary.config( 
  cloud_name = cloud_name, 
  api_key = api_key, 
  api_secret = api_secret 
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
                        
                        # ✨ التعديل هنا: نختار فقط اللينكات اللي فيها ibb.co أو البروكسي
                        # ده هيتجاهل صور الشطرنج وأي صور تانية في اللعبة تماماً
                        if img_url and ('ibb.co' in img_url or 'wsrv.nl' in img_url):
                            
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
        print("👍 مفيش صور من imgbb محتاجة تتنقل، كله تمام!")

migrate_images_to_cloudinary()
