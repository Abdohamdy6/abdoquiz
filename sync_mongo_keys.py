"""
sync_mongo_keys.py
──────────────────
يقرأ الـ commit message ويحدّث مفاتيح MongoDB.

طريقة الاستخدام:
  لما تنقل ملف، اكتب في الـ commit message:
  MOVE: questions/old_folder/file.json -> questions/new_folder/file.json

  ممكن تنقل أكثر من ملف في نفس الـ commit:
  MOVE: questions/folderA/file1.json -> questions/folderB/file1.json
  MOVE: questions/folderA/file2.json -> questions/folderB/file2.json
"""

import os
import re
import subprocess
from pathlib import Path
from pymongo import MongoClient

MONGO_URI       = os.environ.get("MONGO_URI")
REPO_PATH       = Path(".")
DB_NAME         = "hamdy_quiz_db"
COLLECTION_NAME = "used_questions"

if not MONGO_URI:
    print("❌ MONGO_URL غير موجود في environment variables!")
    exit(1)


def get_moves_from_commit():
    result = subprocess.run(
        ["git", "log", "-1", "--format=%B"],
        capture_output=True, text=True, cwd=REPO_PATH
    )
    message = result.stdout
    print("=== Commit Message ===")
    print(message)
    print("=====================")

    # ابحث عن كل سطر فيه MOVE: old -> new
    pattern = r"MOVE:\s*(.+?)\s*->\s*(.+)"
    moves = re.findall(pattern, message)
    return [(old.strip(), new.strip()) for old, new in moves]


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
    print("🔍 جاري قراءة الـ commit message...")
    moves = get_moves_from_commit()

    if not moves:
        print("⚠️  ما في MOVE في الـ commit message — تم التخطي.")
    else:
        print(f"📦 وجدت {len(moves)} ملف منقول:")
        for old, new in moves:
            print(f"   • {old}  →  {new}")
        update_mongo(moves)
        print("\n✅ تم كل شيء!")
