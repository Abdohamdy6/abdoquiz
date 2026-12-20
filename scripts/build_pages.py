#!/usr/bin/env python3
"""Build static output for Cloudflare Pages in dist_pages/ (stdlib only)."""

from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = ROOT / "templates"
STATIC_DIR = ROOT / "static"
OUT_DIR = ROOT / "dist_pages"

PAGE_MAP = {
    "index.html": "index.html",
    "cardiac-ecg-game.html": "ecg-game.html",
    "Acute_abdomen.html": "abdomen-game.html",
    "tamtheel_reveal.html": "actor.html",
    "rasm_drawer.html": "drawer.html",
    "wager.html": "wager.html",
    "admin.html": "admin.html",
}

HEADERS_CONTENT = """/static/*
  Cache-Control: public, max-age=604800

/*.html
  Cache-Control: public, max-age=0, must-revalidate
"""


def main() -> None:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for src_name, dest_name in PAGE_MAP.items():
        src_path = TEMPLATES_DIR / src_name
        dest_path = OUT_DIR / dest_name
        if src_name == "index.html":
            content = src_path.read_text(encoding="utf-8")
            content = re.sub(r"\{%\s*(?:raw|endraw)\s*%\}", "", content)
            assert "{% raw %}" not in content and "{% endraw %}" not in content, (
                "Found leftover Jinja raw/endraw tags in index.html"
            )
            dest_path.write_text(content, encoding="utf-8")
        else:
            shutil.copy2(src_path, dest_path)

    static_out = OUT_DIR / "static"
    shutil.copytree(STATIC_DIR, static_out)

    (static_out / "404.html").write_text(
        "<!doctype html><title>404</title><p>Not Found</p>\n",
        encoding="utf-8",
    )
    (OUT_DIR / "_headers").write_text(HEADERS_CONTENT, encoding="utf-8")

    static_file_count = sum(1 for p in static_out.rglob("*") if p.is_file())
    print(
        f"Built Cloudflare Pages output in {OUT_DIR.relative_to(ROOT)}: "
        f"{len(PAGE_MAP)} HTML pages, {static_file_count} static files."
    )


if __name__ == "__main__":
    main()
