"""Generate offline reader pages from the same PDF distributed with Muster."""
from pathlib import Path
import hashlib, json
import fitz
from PIL import Image
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1]/'src'
pdf = root / "learn.pdf"
out = root / "engine/assets"
reader = PdfReader(pdf)
numbers = {p.indirect_reference.idnum: i for i, p in enumerate(reader.pages)}
pages = []
with fitz.open(pdf) as doc:
    for _, title, n in doc.get_toc():
        assert n == len(pages) + 1
        page = doc[n-1]
        pix = page.get_pixmap(matrix=fitz.Matrix(2,2))
        image = Image.frombytes("RGB", (pix.width,pix.height), pix.samples)
        image.save(out / f"guide{n}.webp", quality=90, method=4)
        links = []
        for ref in reader.pages[n-1].get("/Annots", []):
            a = ref.get_object()
            if a.get("/Subtype") != "/Link":
                continue
            target = numbers[a["/Dest"][0].idnum] if "/Dest" in a else a["/A"]["/URI"]
            x,y,r,b = map(float,a["/Rect"])
            links.append([target,x,792-b,r-x,b-y])
        pages.append(dict(title=title, links=links, text=page.get_text()))
    assert len(pages) == len(doc)
(out / "guide.json").write_text(json.dumps(dict(pages=pages,sha256=hashlib.sha256(pdf.read_bytes()).hexdigest())))
