#!/usr/bin/env python3
"""Check that the redaction tool works correctly on THIS machine.

    <your redaction python> selftest.py

It builds its own test documents in a temporary folder, runs every format the
tool claims to read, and checks the answers against what it planted. It needs
no documents of your own and asks you to judge nothing.

Run it after setting up on a new machine, or after changing redact.py. Every
check below exists because that exact thing was once broken: a Word file read
as compressed bytes and reported clean, a spreadsheet whose repeated names
silently vanished, dates that were invisible because Excel stores them as
numbers, a PDF that arrived one word per line.

Nothing is uploaded. Nothing leaves the temporary folder, which is deleted at
the end.
"""
import sys, os, re, csv, zipfile, tempfile, shutil, traceback

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import redact

CHECKS = []


def check(name):
    def wrap(fn):
        CHECKS.append((name, fn))
        return fn
    return wrap


# ------------------------------------------------------------------ fixtures

def write_docx(path):
    """A Word file with a name split across runs, an entity, and a table."""
    doc = ('<?xml version="1.0"?><w:document xmlns:w="x"><w:body>'
           '<w:p><w:r><w:t>Client: </w:t></w:r><w:r><w:t>Mari</w:t></w:r>'
           '<w:r><w:t>anne Vachon</w:t></w:r></w:p>'
           '<w:p><w:r><w:t>Known as &quot;Mimi&quot;</w:t></w:r></w:p>'
           '<w:tbl><w:tr><w:tc><w:p><w:r><w:t>Phone</w:t></w:r></w:p></w:tc>'
           '<w:tc><w:p><w:r><w:t>450-555-0177</w:t></w:r></w:p></w:tc>'
           '</w:tr></w:tbl></w:body></w:document>')
    # ZIP_DEFLATED, because that is what Word writes -- with ZIP_STORED the
    # text is readable as plain bytes and the test proves nothing
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", doc)


def write_xlsx(path, sheets=1):
    """A workbook with a repeated name, a skipped cell, and a real date."""
    ss = ('<?xml version="1.0"?><sst>'
          '<si><t>Name</t></si><si><t>DOB</t></si><si><t>Notes</t></si>'
          '<si><t>Samantha Reed</t></si>'
          '<si><t>Ref 12 rue Principale, Granby</t></si>'
          '<si><t>Second tab</t></si></sst>')
    # row 3 skips columns B and C: exactly what Excel writes for empty cells
    s1 = ('<?xml version="1.0"?><worksheet><sheetData>'
          '<row r="1"><c r="A1" t="s"><v>0</v></c>'
          '<c r="B1" t="s"><v>1</v></c><c r="C1" t="s"><v>2</v></c></row>'
          '<row r="2"><c r="A2" t="s"><v>3</v></c>'
          '<c r="B2" s="2"><v>31027</v></c></row>'
          '<row r="3"><c r="A3" t="s"><v>3</v></c>'
          '<c r="D3" t="s"><v>4</v></c></row>'
          '</sheetData></worksheet>')
    s2 = ('<?xml version="1.0"?><worksheet><sheetData>'
          '<row r="1"><c r="A1" t="s"><v>5</v></c></row>'
          '</sheetData></worksheet>')
    styles = ('<?xml version="1.0"?><styleSheet>'
              '<numFmts count="1"><numFmt numFmtId="164" formatCode="d/m/yyyy"/>'
              '</numFmts><cellXfs count="3">'
              '<xf numFmtId="0"/><xf numFmtId="0"/><xf numFmtId="164"/>'
              '</cellXfs></styleSheet>')
    tabs = '<sheet name="Clients" sheetId="1" r:id="rId1"/>'
    rels = '<Relationship Id="rId1" Target="worksheets/sheet1.xml"/>'
    if sheets > 1:
        tabs += '<sheet name="Notes/2026" sheetId="2" r:id="rId2"/>'
        rels += '<Relationship Id="rId2" Target="worksheets/sheet2.xml"/>'
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("xl/workbook.xml",
                   '<?xml version="1.0"?><workbook xmlns:r="R"><sheets>'
                   + tabs + '</sheets></workbook>')
        z.writestr("xl/_rels/workbook.xml.rels",
                   '<?xml version="1.0"?><Relationships>' + rels
                   + '</Relationships>')
        z.writestr("xl/sharedStrings.xml", ss)
        z.writestr("xl/styles.xml", styles)
        z.writestr("xl/worksheets/sheet1.xml", s1)
        if sheets > 1:
            z.writestr("xl/worksheets/sheet2.xml", s2)


def write_ods(path):
    cell = ('<table:table-cell office:value-type="string">'
            '<text:p>{}</text:p></table:table-cell>')
    rows = ""
    for r in (["Name", "City"], ["Zoë Tremblay", "Granby"]):
        rows += ("<table:table-row>" + "".join(cell.format(c) for c in r)
                 + '<table:table-cell table:number-columns-repeated="1013"/>'
                 + "</table:table-row>")
    content = ('<?xml version="1.0"?><office:document-content '
               'xmlns:office="o" xmlns:table="t" xmlns:text="x">'
               '<office:body><office:spreadsheet>'
               '<table:table table:name="Feuille 1">' + rows +
               "</table:table></office:spreadsheet></office:body>"
               "</office:document-content>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("content.xml", content)


def write_pdf(path):
    """A hand-built PDF with a real text layer and a correct xref table."""
    body = ("BT /F1 12 Tf 72 720 Td (Client Name: Marianne Vachon) Tj "
            "0 -18 Td (Phone: 450-555-0177) Tj ET")
    objs = [
        "<</Type/Catalog/Pages 2 0 R>>",
        "<</Type/Pages/Kids[3 0 R]/Count 1>>",
        "<</Type/Page/Parent 2 0 R/MediaBox[0 0 612 792]/Contents 4 0 R"
        "/Resources<</Font<</F1 5 0 R>>>>>>",
        f"<</Length {len(body)}>>stream\n{body}\nendstream",
        "<</Type/Font/Subtype/Type1/BaseFont/Helvetica>>",
    ]
    out = "%PDF-1.4\n"
    offsets = []
    for i, o in enumerate(objs, 1):
        offsets.append(len(out))
        out += f"{i} 0 obj{o}endobj\n"
    start = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n"
    for off in offsets:
        out += f"{off:010d} 00000 n \n"
    out += (f"trailer<</Size {len(objs) + 1}/Root 1 0 R>>\n"
            f"startxref\n{start}\n%%EOF\n")
    open(path, "wb").write(out.encode("latin-1"))


def write_refusals(d):
    open(os.path.join(d, "old.doc"), "wb").write(b"\xd0\xcf\x11\xe0" + b"\x00" * 40)
    open(os.path.join(d, "note.rtf"), "wb").write(br"{\rtf1\ansi Marianne}")
    with zipfile.ZipFile(os.path.join(d, "note.pages"), "w") as z:
        z.writestr("Index/Document.iwa", b"\x00\x01\x02")


# -------------------------------------------------------------------- checks

@check("plain text is read")
def _(d):
    p = os.path.join(d, "note.txt")
    open(p, "w", encoding="utf-8").write("Marianne Vachon, 450-555-0177")
    t, r, n, g = redact.read_text(p)
    assert r is None, f"refused: {r}"
    assert "Marianne Vachon" in t
    return "29 characters"


@check("Word: a name split across runs is reassembled")
def _(d):
    p = os.path.join(d, "note.docx")
    write_docx(p)
    t, r, n, g = redact.read_text(p)
    assert r is None, f"refused: {r}"
    assert "Marianne Vachon" in t, f"got {t!r}"
    assert "Mari anne" not in t, "markup was replaced with a space, not deleted"
    return "Mari|anne Vachon rejoined"


@check("Word: XML entities are unescaped")
def _(d):
    t, _, _, _ = redact.read_text(os.path.join(d, "note.docx"))
    assert '"Mimi"' in t, f"entity survived: {t!r}"
    return '&quot; became "'


@check("Word: an embedded table is reported")
def _(d):
    _, _, notes, _ = redact.read_text(os.path.join(d, "note.docx"))
    assert any("table" in x for x in notes), f"no table note: {notes}"
    return "table detected and flagged"


@check("Excel: a repeated name is not deduplicated away")
def _(d):
    p = os.path.join(d, "book.xlsx")
    write_xlsx(p)
    t, r, n, sheets = redact.read_text(p)
    assert r is None, f"refused: {r}"
    assert t.count("Samantha Reed") == 2, \
        f"appears {t.count('Samantha Reed')} times, planted twice"
    return "both occurrences present"


@check("Excel: a skipped cell does not shift the columns")
def _(d):
    _, _, _, sheets = redact.read_text(os.path.join(d, "book.xlsx"))
    row = sheets[0][1][2]
    assert len(row) == 4 and row[1] == "" and row[2] == "" \
        and row[3].startswith("Ref"), f"row 3 came out as {row!r}"
    return "D3 stayed in column D"


@check("Excel: a date stored as a number is read as a date")
def _(d):
    _, _, _, sheets = redact.read_text(os.path.join(d, "book.xlsx"))
    assert sheets[0][1][1][1] == "1984-12-11", \
        f"got {sheets[0][1][1][1]!r}, expected 1984-12-11"
    return "31027 -> 1984-12-11"


@check("Excel: several tabs come back named")
def _(d):
    p = os.path.join(d, "multi.xlsx")
    write_xlsx(p, sheets=2)
    _, _, _, sheets = redact.read_text(p)
    assert [n for n, _ in sheets] == ["Clients", "Notes/2026"], \
        f"got {[n for n, _ in sheets]}"
    return "Clients, Notes/2026"


@check("OpenDocument: rows read, 1013 blank columns not expanded")
def _(d):
    p = os.path.join(d, "sheet.ods")
    write_ods(p)
    t, r, n, sheets = redact.read_text(p)
    assert r is None, f"refused: {r}"
    assert sheets[0][0] == "Feuille 1", f"tab name {sheets[0][0]!r}"
    assert len(sheets[0][1][1]) == 2, f"row width {len(sheets[0][1][1])}"
    assert "Zoë Tremblay" in t
    return "2 columns, accents intact"


@check("PDF: text layer read, and not one word per line")
def _(d):
    p = os.path.join(d, "note.pdf")
    write_pdf(p)
    t, r, n, g = redact.read_text(p)
    assert r is None, f"refused: {r}"
    assert "Marianne Vachon" in t, f"got {t!r}"
    line = [l for l in t.splitlines() if "Marianne" in l][0]
    assert "Client Name" in line, f"fragmented: {line!r}"
    return "label and value on one line"


@check("unreadable files are refused BY NAME, never read badly")
def _(d):
    write_refusals(d)
    for name, expect in (("old.doc", "old-style"), ("note.rtf", "RTF"),
                         ("note.pages", "Pages")):
        t, r, n, g = redact.read_text(os.path.join(d, name))
        assert t is None and r and expect in r, f"{name}: text={t!r} refusal={r!r}"
    return "3 of 3 refused with a reason"


@check("a spreadsheet is written back as .csv, one file per tab")
def _(d):
    p = os.path.join(d, "multi.xlsx")
    t, _, _, sheets = redact.read_text(p)
    fake = [("person", "Samantha Reed")]
    dests, missed = redact.save_masked(p, t, fake, sheets)
    assert len(dests) == 2, f"wrote {dests}"
    assert all(x.endswith(".csv") for x in dests), dests
    assert "Notes_2026" in dests[1], f"slash not sanitised: {dests[1]}"
    return os.path.basename(dests[0]) + " + 1 more"


@check("csv output survives commas, newlines and accents")
def _(d):
    grid = [("S", [["Name", "Note"],
                   ["Zoë Vachon", "Called 5 May, said\nsee 12 rue Principale"]])]
    p = os.path.join(d, "quote.xlsx")
    dests, _ = redact.save_masked(p, "", [], grid)
    rows = list(csv.reader(open(dests[0], encoding="utf-8-sig")))
    assert rows[1][0] == "Zoë Vachon", rows
    assert "\n" in rows[1][1] and "," in rows[1][1], rows
    return "round-tripped as 2 columns"


@check("a span crossing a cell boundary is REPORTED, not silently left")
def _(d):
    grid = [("S", [["Marianne", "Vachon"]])]
    p = os.path.join(d, "boundary.xlsx")
    dests, missed = redact.save_masked(p, "", [("person", "Marianne\tVachon")],
                                      grid)
    assert missed == ["Marianne\tVachon"], f"missed={missed}"
    return "reported, as it must be"


@check("plain text input still writes .txt, not .csv")
def _(d):
    p = os.path.join(d, "note.txt")
    t, _, _, g = redact.read_text(p)
    dests, _ = redact.save_masked(p, t, [("person", "Marianne Vachon")], g)
    assert len(dests) == 1 and dests[0].endswith(".txt"), dests
    assert "[PERSON]" in open(dests[0], encoding="utf-8").read()
    return "note.redacted.txt"


# Name the launcher this platform actually builds -- saying "Redact.app" on a
# machine that has a Redact.bat next to the script reads as a different tool.
# Same dispatch as make_launcher.py.
LAUNCHER = {"darwin": "Redact.app", "win32": "Redact.bat"}.get(sys.platform, "Redact.sh")


@check(f"this Python can open a window (needed for {LAUNCHER})")
def _(d):
    import tkinter
    r = tkinter.Tk(); r.withdraw(); r.destroy()
    return f"Tk {tkinter.TkVersion}"


@check("the model loads offline and finds a planted name")
def _(d):
    model = redact.load_model()
    uniq, ms = redact.scan(model, "Intake by Marianne Vachon, 450-555-0177, "
                                  "on 3 March. File CLSC-2026-88431.")
    found = {s for _, s in uniq}
    assert "Marianne Vachon" in found, f"found {found}"
    assert any("450-555-0177" in s for s in found), f"found {found}"
    offline = os.environ.get("HF_HUB_OFFLINE") == "1"
    return (f"{len(uniq)} spans in {ms:.0f} ms, "
            f"network {'locked' if offline else 'NOT locked (first run?)'}")


# ---------------------------------------------------------------------- main

def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    print(f"Python  {sys.version.split()[0]}")
    print(f"Platform {sys.platform}")
    print(f"Testing  {os.path.abspath(redact.__file__)}\n")

    d = tempfile.mkdtemp(prefix="redact-selftest-")
    passed = failed = 0
    try:
        for name, fn in CHECKS:
            try:
                detail = fn(d)
                print(f"  PASS  {name}\n          {detail}")
                passed += 1
            except Exception as e:
                failed += 1
                first = traceback.format_exc().strip().splitlines()[-1]
                print(f"  FAIL  {name}\n          {first}")
    finally:
        shutil.rmtree(d, ignore_errors=True)

    print(f"\n{passed} passed, {failed} failed, {len(CHECKS)} checks")
    if failed:
        print("\nSomething on this machine does not work. Paste the FAIL lines"
              "\nto Claude Code -- they name the problem and no document of"
              "\nyours is involved, so it is safe to share them.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
