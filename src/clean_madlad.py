import gzip, json, re
from collections import Counter
from pathlib import Path

RAW = Path("data/raw/madlad")
OUT = Path("data/clean/madlad.jsonl")

SITE_SUFFIX = re.compile(r"\s+[–|-]\s+[^–|-]{3,40}$")   # " – Chinland Today Media" at the end of the title
DATE_LINE = re.compile(
    r"^(By \w+ on )?(January|February|March|April|May|June|July|August|"
    r"September|October|November|December) \d{1,2}, \d{4}", re.I)
SPEAKER = re.compile(r"^[A-Z][A-Za-z]{1,15}:\s+")    # "VCTH: " or "Cindy: "
WORD = re.compile(r"[^\W\d_]+")                       # a word = letters only


def clean_lines(text):
    lines = [l.strip() for l in text.split("\n")]
    out = []
    for i, line in enumerate(lines):
        if i == 0:
            line = SITE_SUFFIX.sub("", line)  # only the title line has the site name
        line = line.replace(">>>", "")
        line = SPEAKER.sub("", line).strip()
        if not line or DATE_LINE.match(line):
            continue
        if out and line == out[-1]:          # title repeated twice
            continue
        out.append(line)
    return "\n".join(out)


def english_share(text):
    words = WORD.findall(text.lower())
    english = sum(w in {"the", "and", "of", "to", "is", "in", "for", "that"} for w in words)
    return english / max(len(words), 1)


def is_falam(d):
    burmese = sum("\u1000" <= c <= "\u109f" for c in d["text"])
    return english_share(d["text"]) < 0.10 and burmese < 0.10 * len(d["text"])


# 1) load + clean lines
docs = []
for path in sorted(RAW.glob("*.jsonl.gz")):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for raw in f:
            d = json.loads(raw)
            d["text"] = clean_lines(d["text"].replace("\\n", "\n"))
            docs.append(d)
print("loaded:", len(docs))

# 2) drop documents that are mostly English or Burmese
docs = [d for d in docs if is_falam(d)]
print("after language filter:", len(docs))

# 3) tt -> ṭ, only when the ṭ spelling already exists in the data
vocab = Counter(w for d in docs for w in WORD.findall(d["text"].lower()))
tt_map = {w: w.replace("tt", "ṭ") for w in vocab
          if "tt" in w and w.replace("tt", "ṭ") in vocab}
print("tt words fixed:", len(tt_map))

def fix_tt(text):
    def swap(m):
        w = m.group(0)
        low = w.lower()
        new = tt_map.get(low)
        if not new and low.startswith("tt"):
            new = low.replace("tt", "ṭ", 1)
            if new.replace("tt", "ṭ") in vocab:
                new = new.replace("tt", "ṭ")
        if not new:
            return w
        return new.capitalize() if w[0].isupper() else new
    return WORD.sub(swap, text)

# 4) save
with OUT.open("w", encoding="utf-8") as f:
    for d in docs:
        d["text"] = fix_tt(d["text"])
        f.write(json.dumps(d, ensure_ascii=False) + "\n")

print("words:", sum(len(d["text"].split()) for d in docs))