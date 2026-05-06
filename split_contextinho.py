"""
split_contextinho.py
────────────────────
شغّل هذا السكريبت مرة واحدة بس لتقسيم contextinho_full.json الضخم
إلى ملفات صغيرة — كل puzzle في ملف منفصل.

الاستخدام:
    python split_contextinho.py --src contextinho_full.json --out static/contextinho_data

بعد التشغيل هيكون عندك:
    static/contextinho_data/
    ├── index.json              ← بيانات خفيفة عن كل puzzle (بدون players list)
    └── puzzles/
        ├── puzzle_0001.json    ← كل puzzle في ملف منفصل
        ├── puzzle_0002.json
        └── ...
"""

import json
import os
import argparse
import time

def main():
    parser = argparse.ArgumentParser(description="Split contextinho_full.json into puzzle files")
    parser.add_argument("--src", default="contextinho_full.json", help="Path to contextinho_full.json")
    parser.add_argument("--out", default="static/contextinho_data", help="Output directory")
    args = parser.parse_args()

    src_path = args.src
    out_dir  = args.out
    puzzles_dir = os.path.join(out_dir, "puzzles")

    # Create output directories
    os.makedirs(puzzles_dir, exist_ok=True)

    print(f"📂 Reading {src_path} ...")
    t0 = time.time()

    with open(src_path, encoding="utf-8") as f:
        data = json.load(f)

    print(f"✅ Loaded {len(data)} puzzles in {time.time()-t0:.1f}s")

    index = []
    for puzzle in data:
        puzzle_num = puzzle.get("puzzle") or puzzle.get("id")
        if puzzle_num is None:
            print(f"⚠️  Skipping puzzle with no 'puzzle' field: {str(puzzle)[:80]}")
            continue

        players = puzzle.get("players", [])
        total   = puzzle.get("total", len(players))
        answer  = puzzle.get("answer", players[0] if players else "")

        # Save individual puzzle file
        puzzle_path = os.path.join(puzzles_dir, f"puzzle_{int(puzzle_num):04d}.json")
        with open(puzzle_path, "w", encoding="utf-8") as f:
            json.dump({
                "puzzle":  int(puzzle_num),
                "answer":  answer,
                "players": players,
                "total":   total,
                "source":  puzzle.get("source", "main"),
            }, f, ensure_ascii=False)

        # Add to index (no players list — keeps it tiny)
        index.append({
            "puzzle": int(puzzle_num),
            "total":  total,
        })

    # Save index
    index.sort(key=lambda x: x["puzzle"])
    index_path = os.path.join(out_dir, "index.json")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False)

    print(f"\n✅ Done!")
    print(f"   • {len(index)} puzzle files written → {puzzles_dir}/")
    print(f"   • Index written → {index_path}  ({os.path.getsize(index_path)/1024:.1f} KB)")
    total_size = sum(
        os.path.getsize(os.path.join(puzzles_dir, fn))
        for fn in os.listdir(puzzles_dir)
    )
    print(f"   • Total puzzle data size: {total_size/1024/1024:.1f} MB (split across {len(index)} files)")
    print(f"\n🚀 Now you can delete contextinho_full.json if you want!")

if __name__ == "__main__":
    main()
