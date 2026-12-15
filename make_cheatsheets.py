#!/usr/bin/env python3
"""Regenerate FixErrorGuide cheat-sheet PDFs from the site's CODES data.

RULE (Hossam, 2026-12-15): «حدث ملف البي دي اف كل ماتنزل أكواد جديدة» —
every new batch of codes must regenerate the PDF cheat sheets before
publishing. build_site.py calls build_cheatsheets(CODES) on every build,
so the PDFs can never lag behind the published code pages.

Pure standard library (no reportlab dependency, which vanishes on VM
replacement). Writes each PDF to public/ and mirrors it to the repo root,
which is the deployable site.
"""
import os, textwrap, zlib
from datetime import date

BASE = os.path.dirname(os.path.abspath(__file__))


def _esc(s):
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _clean(s):
    # Helvetica core font is Latin-1; map common punctuation, drop the rest.
    repl = {"—": "-", "–": "-", "‘": "'", "’": "'", "“": '"', "”": '"',
            "…": "...", "·": "-", "×": "x", "°": " deg"}
    for k, v in repl.items():
        s = s.replace(k, v)
    return s.encode("latin-1", "ignore").decode("latin-1")


def _pdf(pages, title):
    """pages: list of pages, each a list of (text, size, bold, gap_after)."""
    objs = []

    def add(body):
        objs.append(body if isinstance(body, bytes) else body.encode("latin-1"))
        return len(objs)

    font_r = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_b = add("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")
    page_ids = []
    for lines in pages:
        stream = []
        y = 800
        for text, size, bold, gap in lines:
            stream.append(
                f"BT /{'F2' if bold else 'F1'} {size} Tf 48 {y} Td ({_esc(_clean(text))}) Tj ET")
            y -= size + 4 + gap
        data = zlib.compress("\n".join(stream).encode("latin-1"))
        content = add(b"<< /Length " + str(len(data)).encode() +
                      b" /Filter /FlateDecode >>\nstream\n" + data + b"\nendstream")
        page_ids.append(add(
            f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 595 842] "
            f"/Resources << /Font << /F1 {font_r} 0 R /F2 {font_b} 0 R >> >> "
            f"/Contents {content} 0 R >>"))
    kids = " ".join(f"{i} 0 R" for i in page_ids)
    pages_id = add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>")
    for i in page_ids:  # patch parent reference
        objs[i - 1] = objs[i - 1].replace(b"/Parent 0 0 R",
                                          f"/Parent {pages_id} 0 R".encode())
    info = add(f"<< /Title ({_esc(_clean(title))}) /Author (FixErrorGuide) >>")
    catalog = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>")

    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for n, body in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{n} 0 obj\n".encode() + body + b"\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode()
    for off in offsets:
        out += f"{off:010d} 00000 n \n".encode()
    out += (f"trailer\n<< /Size {len(objs) + 1} /Root {catalog} 0 R "
            f"/Info {info} 0 R >>\nstartxref\n{xref}\n%%EOF\n").encode()
    return bytes(out)


def _sheet(codes, title, intro):
    lines = [(title, 19, True, 4)]
    for w in textwrap.wrap(intro, 92):
        lines.append((w, 10, False, 0))
    lines.append((f"{len(codes)} error codes - updated {date.today().isoformat()} - fixerrorguide.com",
                  10, True, 8))
    groups = {}
    for c in codes:
        groups.setdefault((c["appliance"], c["brand"]), []).append(c)
    for (appliance, brand), items in groups.items():
        lines.append((f"{brand} {appliance}", 14, True, 4))
        for c in items:
            lines.append((f"{c['code']}  -  {brand} {appliance}", 11, True, 0))
            for w in textwrap.wrap(c["meaning"], 96):
                lines.append((w, 9.5, False, 0))
            first = c["checks"][0] if c.get("checks") else ""
            if first:
                for w in textwrap.wrap("First check: " + first, 96):
                    lines.append((w, 9.5, False, 0))
            lines.append((f"Full guide: fixerrorguide.com/{c['slug']}", 9, False, 7))
    lines.append(("Safety first: unplug the appliance before any check beyond the door, "
                  "filter and taps. Full step-by-step guides, repair costs and free tools "
                  "at fixerrorguide.com", 9, False, 0))
    # paginate: A4, top y=800, bottom margin ~48
    pages, page, y = [], [], 800
    for text, size, bold, gap in lines:
        need = size + 4 + gap
        if y - need < 48 and page:
            pages.append(page)
            page, y = [], 800
        page.append((text, size, bold, gap))
        y -= need
    if page:
        pages.append(page)
    return _pdf(pages, title)


SHEETS = [
    ("error-code-cheat-sheet.pdf", None,
     "Appliance Error Code Cheat Sheet",
     "Every error code covered on FixErrorGuide in one printable file: what each "
     "code means, the first safe check to try, and the link to the full guide."),
    ("washer-error-code-cheat-sheet.pdf", "Washer",
     "Washer Error Code Cheat Sheet",
     "Every washer error code covered on FixErrorGuide: what it means, the first "
     "safe check to try, and the link to the full guide."),
    ("dryer-troubleshooting-cheat-sheet.pdf", "Dryer",
     "Dryer Error Code Cheat Sheet",
     "Every dryer error code covered on FixErrorGuide: what it means, the first "
     "safe check to try, and the link to the full guide."),
    ("fridge-troubleshooting-cheat-sheet.pdf", "Refrigerator",
     "Fridge Error Code Cheat Sheet",
     "Every refrigerator error code covered on FixErrorGuide: what it means, the "
     "first safe check to try, and the link to the full guide."),
]


def build_cheatsheets(codes):
    results = {}
    for filename, appliance, title, intro in SHEETS:
        subset = [c for c in codes if appliance is None or c["appliance"] == appliance]
        if not subset:
            continue
        data = _sheet(subset, title, intro)
        for dest in (os.path.join(BASE, "public", filename),
                     os.path.join(BASE, filename)):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as f:
                f.write(data)
        results[filename] = len(subset)
        print(f"PDF {filename}: {len(subset)} codes, {len(data)} bytes")
    return results
