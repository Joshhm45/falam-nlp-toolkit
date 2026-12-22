from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET

RAW = Path("data/raw/bible")
OUT = Path("data/interim")

# Word's XML uses this "namespace" prefix on every tag
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

for path in sorted(RAW.glob("*.docx")):
    with zipfile.ZipFile(path) as z:
        xml_bytes = z.read("word/document.xml")   # the main text lives here

    root = ET.fromstring(xml_bytes)
    lines = []
    for para in root.iter(W + "p"):               # <w:p> = one paragraph
        text = "".join(t.text or "" for t in para.iter(W + "t"))  # <w:t> = a piece of text
        lines.append(text)

    out_file = OUT / (path.stem + ".txt")
    out_file.write_text("\n".join(lines), encoding="utf-8")
    print(f"{path.name}: {len(lines)} lines")

# Pslams pdf
from pypdf import PdfReader

reader = PdfReader(RAW / "19_PSA.pdf")
pages = [page.extract_text() or "" for page in reader.pages]   # text of every page
(OUT / "Psalms.txt").write_text("\n".join(pages), encoding="utf-8")
print(f"Psalms: {len(pages)} pages")