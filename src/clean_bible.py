from pathlib import Path
import re

IN = Path("data/interim")
OUT = Path("data/clean")

# Broken character -> correct character
FIXES = {
    "ò": "ṭ", "Ò": "Ṭ",
    "ö": "“", "ù": "”",
    "ð": "‘", "ó": "’",
}

# A chapter title alone on its line, like "Kolose 1" or "1 Korin 12"
TITLE = re.compile(r"^([123] )?(Johan|Korin|Piter|Thesalon|Timote|Kolose) \d+$")


def fix_characters(text):
    for wrong, right in FIXES.items():
        text = text.replace(wrong, right)
    return text.replace("BA W I P A", "BAWIPA")


def keep_chapters(text):
    """Keep only the lines between a chapter title and the website footer."""
    kept = []
    inside = False
    for line in text.split("\n"):
        line = line.strip()
        if TITLE.match(line):
            inside = True
        elif line.isdigit() or line.startswith(("[Remove", "Copyright")):
            inside = False
        if inside and line:
            kept.append(line)
    return "\n".join(kept)


def split_numbers(text):
    """1Kolose -> 1 Kolose"""
    return re.sub(r"(\d)(?=[^\W\d_]|[“‘])", r"\1 ", text)


def remove_page_numbers(text):
    """The Psalms PDF uses pages 594 to 714."""
    lines = text.split("\n")
    return "\n".join(l for l in lines
                     if not (l.strip().isdigit() and 594 <= int(l) <= 714))


for path in sorted(IN.glob("*.txt")):
    text = fix_characters(path.read_text(encoding="utf-8"))
    if path.stem == "Psalms":
        text = remove_page_numbers(text)
    else:
        text = keep_chapters(text)
    text = split_numbers(text)
    (OUT / path.name).write_text(text, encoding="utf-8")
    print(f"{path.name}: {len(text.split())} words")