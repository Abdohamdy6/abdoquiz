"""
sync_mongo_keys.py
──────────────────
يكتشف أوتوماتيك الملفات اللي اتنقلت في الـ repo
ويحدّث مفاتيح MongoDB بدون ما يمسح أي بيانات.

الاستخدام:
    1. انقل الملفات في GitHub وعمل pull على جهازك
    2. شغّل: python3 sync_mongo_keys.py
"""

import os
import subprocess
from pathlib import Path
from pymongo import MongoClient

# ══════════════════════════════════════════
#  ⚙️  إعدادات — غيّر السطرين دول فقط
# ══════════════════════════════════════════
MONGO_URI  = os.environ.get("MONGO_URI")
REPO_PATH  = Path(".")
# ══════════════════════════════════════════

DB_NAME         = "hamdy_quiz_db"
COLLECTION_NAME = "used_questions"
QUESTIONS_DIR   = "questions"   # اسم فولدر الأسئلة داخل الـ repo


if not MONGO_URI:
    print("❌ MONGO_URI غير موجود في environment variables!")
    exit(1)


def get_renamed_files():
    """يجيب الملفات اللي اتنقلت/اتسمّت من آخر commit."""
    try:
        result = subprocess.run(
            ["git", "diff", "--name-status", "HEAD~1", "HEAD"],
            capture_output=True, text=True, cwd=REPO_PATH
        )
        lines = result.stdout.strip().splitlines()
    except Exception as e:
        print(f"❌ فشل git diff: {e}")
        return []

    moves = []
    for line in lines:
        parts = line.split("\t")
        # R = renamed/moved  →  R100\told_path\tnew_path
        if parts[0].startswith("R") and len(parts) == 3:
            old, new = parts[1], parts[2]
            # بس الملفات داخل فولدر الأسئلة
            if old.startswith(QUESTIONS_DIR) and new.startswith(QUESTIONS_DIR):
                moves.append((old, new))
    return moves


def update_mongo(moves):
    client = MongoClient(MONGO_URI)
    col    = client[DB_NAME][COLLECTION_NAME]

    for old_key, new_key in moves:
        print(f"\n🔄 {old_key}  →  {new_key}")
        updated = 0
        for doc in col.find({}, {"_id": 1, "used": 1, "used_km": 1}):
            used    = doc.get("used", {})
            used_km = doc.get("used_km", {})
            changed = False
            if old_key in used:
                used[new_key] = used.pop(old_key)
                changed = True
            if old_key in used_km:
                used_km[new_key] = used_km.pop(old_key)
                changed = True
            if changed:
                col.update_one(
                    {"_id": doc["_id"]},
                    {"$set": {"used": used, "used_km": used_km}}
                )
                updated += 1
        print(f"   ✅ تم تحديث {updated} يوزر")

    client.close()


if __name__ == "__main__":
    print("🔍 جاري البحث عن ملفات منقولة...")
    moves = get_renamed_files()

    if not moves:
        print("⚠️  ما في ملفات منقولة في آخر commit.")
        print("    تأكد إنك عملت git pull وإن الـ commit فيه نقل ملفات.")
    else:
        print(f"📦 وجدت {len(moves)} ملف منقول:")
        for old, new in moves:
            print(f"   • {old}  →  {new}")
        update_mongo(moves)
        print("\n✅ تم كل شيء!")
