from pathlib import Path
import re

MAPS_DIR = Path("static/maps")
LAND_COLOR = "#d4b24c"   # مصفر
BG_COLOR = "#0b3d91"     # ازرق بحري

def merge_svg_style(tag: str) -> str:
    if 'style="' in tag:
        tag = re.sub(
            r'style="([^"]*)"',
            lambda m: f'style="{update_style(m.group(1))}"',
            tag,
            count=1
        )
    else:
        tag = tag.replace("<svg", f'<svg style="background:{BG_COLOR};"', 1)
    return tag

def update_style(style: str) -> str:
    style = style.strip().rstrip(";")
    if re.search(r'background\s*:', style, flags=re.IGNORECASE):
        style = re.sub(r'background\s*:\s*[^;"]+', f'background:{BG_COLOR}', style, flags=re.IGNORECASE)
    else:
        style = f"{style}; background:{BG_COLOR}" if style else f"background:{BG_COLOR}"
    return style

def recolor_svg(path: Path):
    text = path.read_text(encoding="utf-8", errors="ignore")
    original = text

    text = re.sub(r"<svg\b[^>]*>", lambda m: merge_svg_style(m.group(0)), text, count=1, flags=re.IGNORECASE)

    text = re.sub(r'fill="#000000"', f'fill="{LAND_COLOR}"', text, flags=re.IGNORECASE)
    text = re.sub(r"fill='#000000'", f"fill='{LAND_COLOR}'", text, flags=re.IGNORECASE)
    text = re.sub(r'fill="rgb\(0\s*,\s*0\s*,\s*0\)"', f'fill="{LAND_COLOR}"', text, flags=re.IGNORECASE)
    text = re.sub(r"fill='rgb\(0\s*,\s*0\s*,\s*0\)'", f"fill='{LAND_COLOR}'", text, flags=re.IGNORECASE)

    text = re.sub(r'fill\s*:\s*#000000', f'fill:{LAND_COLOR}', text, flags=re.IGNORECASE)
    text = re.sub(r'fill\s*:\s*rgb\(0\s*,\s*0\s*,\s*0\)', f'fill:{LAND_COLOR}', text, flags=re.IGNORECASE)

    if text != original:
        path.write_text(text, encoding="utf-8")
        print(f"updated: {path}")

def main():
    if not MAPS_DIR.exists():
        raise SystemExit(f"Folder not found: {MAPS_DIR}")

    files = sorted(MAPS_DIR.glob("*.svg"))
    if not files:
        raise SystemExit("No svg files found")

    for f in files:
        recolor_svg(f)

if __name__ == "__main__":
    main()
