"""
Run this ONCE in your project root to rename all chrono_explorer GeoJSON files.
Replaces spaces with underscores so Vercel can serve them without issues.

Usage:
    python rename_chrono_files.py
"""
import os
from pathlib import Path

folder = Path(__file__).parent / "static" / "chrono_explorer"

if not folder.exists():
    print(f"Folder not found: {folder}")
    exit(1)

renamed = 0
skipped = 0

for f in sorted(folder.glob("*.geojson")):
    if " " in f.name:
        new_name = f.name.replace(" ", "_")
        new_path = f.parent / new_name
        if new_path.exists():
            print(f"  SKIP (exists): {f.name}")
            skipped += 1
        else:
            f.rename(new_path)
            print(f"  ✓ {f.name}  →  {new_name}")
            renamed += 1
    else:
        pass  # already fine

print(f"\nDone — {renamed} renamed, {skipped} skipped.")
