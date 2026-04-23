"""
sync_mongo_keys.py
──────────────────
يكتشف أوتوماتيك الملفات اللي اتنقلت في الـ repo
ويحدّث مفاتيح MongoDB بدون ما يمسح أي بيانات.
"""

import os
import subprocess
from pathlib import Path
from pymongo import MongoClient

# ══════════════════════════════════════════
#  ⚙️  إعدادات
# ══════════════════════════════════════════
MONGO_URI       = os.environ.get("MONGO_URL")
REPO_PATH       = Path(".")
DB_NAME         = "hamdy_quiz_db"
COLLECTION_NAME = "used_questions"
QUESTIONS_DIR   = "questions"
# ══════════════════════════════════════════

if not MONGO_URI:
    print("❌ MONGO_URL غير موجود في environment variables!")
    exit(1)


def get_renamed_files():
    """يجيب الملفات اللي اتنقلت — يدعم R (rename) وD+A (delete+add من GitHub UI)."""
    try:
        result = subprocess.run(
            ["git", "diff", "--name-status", "HEAD~1", "HEAD"],
            capture_output=True, text=True, cwd=REPO_PATH
        )
        lines = result.stdout.strip().splitlines()
    except Exception as e:
        print(f"❌ فشل git diff: {e}")
        return []

    moves   = []
    deleted = set()
    added   = set()

    for line in lines:
        parts  = line.split("\t")
        status = parts[0]

        # حالة 1: git عارف إنه rename مباشرة
        if status.startswith("R") and len(parts) == 3:
            old, new = parts[1], parts[2]
            if old.startswith(QUESTIONS_DIR) and new.startswith(QUESTIONS_DIR):
                moves.append((old, new))

        # حالة 2: GitHub UI عمل delete + add
        elif status == "D" and len(parts) == 2:
            path = parts[1]
            if path.startswith(QUESTIONS_DIR) and path.endswith(".json"):
                deleted.add(path)

        elif status == "A" and len(parts) == 2:
            path = parts[1]
            if path.startswith(QUESTIONS_DIR) and path.endswith(".json"):
                added.add(path)

    # طابق deleted مع added بنفس اسم الملف
    for old in deleted:
        old_name = Path(old).name
        for new in added:
            if Path(new).name == old_name and old != new:
                moves.append((old, new))
                break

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
    else:
        print(f"📦 وجدت {len(moves)} ملف منقول:")
        for old, new in moves:
            print(f"   • {old}  →  {new}")
        update_mongo(moves)
        print("\n✅ تم كل شيء!")
