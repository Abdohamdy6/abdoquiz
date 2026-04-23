"""
sync_mongo_keys.py
──────────────────
يكتشف الملفات اللي اتنقلت (rename/move) في آخر commit
ويحدّث مفاتيح MongoDB بدون ما يمسح أي بيانات.
"""

import os
import subprocess
from pathlib import Path
from pymongo import MongoClient

MONGO_URI       = os.environ.get("MONGO_URL")
REPO_PATH       = Path(".")
DB_NAME         = "hamdy_quiz_db"
COLLECTION_NAME = "used_questions"
QUESTIONS_DIR   = "questions"

if not MONGO_URI:
    print("❌ MONGO_URL غير موجود في environment variables!")
    exit(1)


def get_moves():
    result = subprocess.run(
        ["git", "diff", "--name-status", "-M", "HEAD~1", "HEAD"],
        capture_output=True, text=True, cwd=REPO_PATH
    )
    print("=== git diff output ===")
    print(result.stdout)
    print("=======================")

    lines   = result.stdout.strip().splitlines()
    moves   = []
    deleted = {}
    added   = {}

    for line in lines:
        parts  = line.split("\t")
        status = parts[0]

        # Rename مباشر (git اكتشفه بنفسه)
        if status.startswith("R") and len(parts) == 3:
            old, new = parts[1], parts[2]
            if old.startswith(QUESTIONS_DIR) and new.startswith(QUESTIONS_DIR):
                moves.append((old, new))

        # Delete
        elif status == "D" and len(parts) == 2:
            path = parts[1]
            if path.startswith(QUESTIONS_DIR) and path.endswith(".json"):
                deleted[Path(path).name] = path

        # Add
        elif status == "A" and len(parts) == 2:
            path = parts[1]
            if path.startswith(QUESTIONS_DIR) and path.endswith(".json"):
                added[Path(path).name] = path

    # طابق deleted مع added بنفس اسم الملف في مسار مختلف
    for name, old_path in deleted.items():
        if name in added:
            new_path = added[name]
            if old_path != new_path:
                moves.append((old_path, new_path))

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
    moves = get_moves()

    if not moves:
        print("⚠️  ما في ملفات منقولة في آخر commit.")
    else:
        print(f"📦 وجدت {len(moves)} ملف منقول:")
        for old, new in moves:
            print(f"   • {old}  →  {new}")
        update_mongo(moves)
        print("\n✅ تم كل شيء!")
