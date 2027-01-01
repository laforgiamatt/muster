"""Release checks for printed cross-references, the practice game and form persistence."""
import io
from pathlib import Path
import fitz
from pypdf import PdfReader, PdfWriter

GUIDE = (Path(__file__).resolve().parents[1]/'src/learn.pdf')


def test_walkthrough():
    with fitz.open(GUIDE) as doc:
        titles = {title[5:]: num for _, title, num in doc.get_toc()}
        for title, page in {"Practice pieces": 40, "Before you play": 7,
                            "Find your primary": 21, "Event deployment": 15,
                            "Turn checklist": 34, "Battle ledger": 37}.items():
            assert titles[title] == page, f"Check printed page reference for {title}"
        source = PdfReader(GUIDE)
        pages = {page.indirect_reference.idnum: i for i, page in enumerate(source.pages)}
        for i, page in enumerate(source.pages):
            targets = [pages[a.get_object()["/Dest"][0].idnum]
                       for a in page.get("/Annots", []) if "/Dest" in a.get_object()]
            if 1 <= i <= 6:
                assert i + 1 in targets, i
            if i == 7:
                assert {6, 20, 14, 33, 36}.issubset(targets)
        assert "B removes B3" in doc[3].get_text()
        assert "A wins control 3–2" in doc[4].get_text()
        assert "One model is destroyed" in doc[titles["Roll a volley"]-1].get_text()
        glossary = " ".join(p.get_text() for p in list(doc)[40:])
        assert all(f"24.{i:02d}" in glossary for i in range(1,39))
        circles = [d["rect"].width for d in doc[titles['Practice pieces']-1].get_drawings() if d["items"][0][0]=="c"]
        for diameter, count in [(72, 6), (40*72/25.4, 1)]:
            assert sum(abs(x - diameter) < .01 for x in circles) == count


def test_worksheets():
    source = PdfReader(GUIDE)
    writer = PdfWriter(clone_from=source)
    expected = {key: "3" if field["/FT"] == "/Tx" else "/Yes"
                for key, field in source.get_fields().items()}
    assert len(expected) >= 101
    for page in writer.pages:
        if "/Annots" in page:
            writer.update_page_form_field_values(page, expected, auto_regenerate=False)
    output = io.BytesIO()
    writer.write(output)
    output.seek(0)
    saved = PdfReader(output).get_fields()
    for name, value in expected.items():
        assert saved[name]["/V"] == value, name


if __name__ == "__main__":
    test_walkthrough()
    test_worksheets()
    print("Practice guide, template scale and saved worksheets passed.")
