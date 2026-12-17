#!/usr/bin/env python3
"""Find and mask direct identifiers in a document, entirely on this computer.

Nothing is uploaded. The model runs locally, the file never leaves the machine.

    double-click Redact.app (Mac) or Redact.bat (Windows)   # pick files, no terminal
    python3 redact.py                          # the same window, from a terminal
    python3 redact.py notes.txt                # one file, printed
    python3 redact.py a.docx b.pdf --write     # several, and save masked copies

What it finds: names, phone numbers, emails, addresses, health/ID numbers,
bank and card numbers, dates of birth, usernames, passwords.

What it reads: plain text (.txt, .md, .csv, code), Word, Excel, PowerPoint,
OpenDocument, and PDF. It works out which from the file's own first bytes, not
from the name on the end. Anything it cannot read, it names and refuses -- it
will never read a file badly and then report finding nothing, which is the most
dangerous thing a redaction tool can do.

What it writes: output matches the shape of the input. A spreadsheet comes
back as a .csv with its rows and columns intact, so it can go straight into
whatever comes next. Everything else comes back as plain text. Fonts, colours
and formulas are not preserved. These are working files to hand to something
else, not replacements for the original.

Run it yourself. It needs no assistant and no network -- the model is already
on this disk, and after the first run this process cannot open a socket at all.
Do NOT ask a cloud assistant, Claude Code included, to run this for you or to
read what it printed. The list it prints IS the confidential part, and anything
an assistant is shown has left this computer. Ask an assistant for a script;
run the script on the document yourself.

What it does NOT find: details that identify someone WITHOUT naming them --
"the only wheelchair-accessible unit in the building", "the only man in the
group". No tool finds those. A person still has to read the result.

It over-masks as well as under-masks. Whether a given span should be removed
depends on your document and your purpose, which this tool cannot know. It
reports what it found and the label it guessed; you decide.
"""
import sys, os, re, csv, time, html, datetime

MODEL = "fastino/gliner2-privacy-filter-PII-multi"

LABELS = ["person", "full_name", "first_name", "last_name", "date_of_birth",
          "email", "phone_number", "address", "street_address", "city",
          "postal_code", "country", "government_id", "national_id_number",
          # health identifiers need naming in their own right: "government_id"
          # alone misses a card number like BCBS-994827103 at any usable
          # threshold, and the label wording matters -- "health_number" finds
          # it, "health_insurance_number" finds nothing
          "health_number", "medical_record_number",
          "passport_number", "drivers_license_number", "tax_id", "bank_account",
          "account_number", "iban", "payment_card", "card_number", "username",
          "ip_address", "password", "api_key", "organization"]


# A file announces what it is in its first few bytes. Names lie -- a .doc that
# Word actually wrote as .docx, a PDF someone renamed to .txt -- so dispatch on
# the bytes. Anything not handled below is refused BY NAME rather than read
# badly, because a confident "found nothing" is the worst thing this can say.
UNREADABLE = [
    (b"\xd0\xcf\x11\xe0", "an old-style Office file (.doc / .xls / .ppt)"),
    (b"{\\rtf",           "an RTF file"),
    (b"\x89PNG",          "an image"),
    (b"\xff\xd8\xff",     "an image"),
    (b"\x1f\x8b",         "a gzip archive"),
]

# The parts of a zipped document that hold words. The rest is schema and
# plumbing, and scanning it would only add noise to the report.
TEXT_PARTS = ("word/document.xml", "word/header", "word/footer",
              "word/footnotes", "word/endnotes", "word/comments",
              "ppt/slides/slide", "ppt/notesSlides/",
              "content.xml")            # OpenDocument text; sheets read below

TABLE_MARKS = ("<w:tbl>", "<w:tbl ", "<a:tbl>", "<a:tbl ", "<table:table")

# Tag closes that end a paragraph, row or cell. Kept as line breaks so the
# text stays readable; every other tag is deleted outright, because Word
# splits a name across runs -- <w:t>Mari</w:t><w:t>anne</w:t> -- and replacing
# those tags with a space would turn it into "Mari anne".
BREAKS = r"</(w:p|a:p|text:p|text:h|w:tr|text:table-row|row|si|c)>"

# Claude Code is a cloud service: a document it reads, or output it is shown,
# has left this computer -- the one thing this tool exists to prevent. So the
# messages below ask it for a TOOL, never for a favour. It writes the script;
# you run the script on the document.
ASK_FOR_A_SCRIPT = (
    'If the cells matter for what you are doing next, ask Claude Code for a '
    'script rather than handing it this file: "write me a script that converts '
    'the tables in a file like this one to .csv, keeping the columns". Then run '
    'that script yourself.'
)

CAVEATS = [
    "The label beside each item is the model's guess, and it is often",
    "wrong about whether something matters in YOUR document. Two things",
    "it cannot judge for you:",
    "  - masking too much can remove what the document is for",
    "  - it does not find details that identify someone without naming",
    "    them, so a clean list does not mean a safe document",
    "Read the list, and read the result, before sharing anything.",
]

# Shown pinned above the results in the window, where it cannot be scrolled
# away. The first sentence is the one people do not expect.
WINDOW_WARNING = (
    "What is below IS the confidential part — the real names, numbers and "
    "addresses out of your documents. Keep it on this machine; do not paste it "
    "into a cloud assistant.\n"
    "Every label is a guess. It over-masks, and it cannot see details that "
    "identify someone without naming them — so a short list does not mean a "
    "safe document. Read the result yourself."
)

REFUSAL_ADVICE = [
    "Rather than read it badly and tell you it found nothing, this tool",
    "skips it.",
    "",
    "Open it in the program that made it and save or export a copy as plain",
    "text, Word or PDF, then run this again.",
    "",
    "If you want Claude Code's help, ask it for a converter, not a conversion",
    "-- it is a cloud service, so the document itself must not be given to it:",
    '  "write me a script that converts files like this to plain text"',
]


def strip_markup(xml):
    """Element text only: tags dropped, paragraph and cell breaks kept."""
    txt = re.sub(BREAKS, "\n", xml)
    txt = re.sub(r"<[^>]+>", "", txt)
    # unescape AFTER the tags are gone, so an escaped &lt;b&gt; in the text is
    # not turned into a tag and then stripped as one
    txt = html.unescape(txt)
    txt = re.sub(r"[ \t]+", " ", txt)
    return "\n".join(l for l in (x.strip() for x in txt.splitlines()) if l)


def looks_tabular(text):
    """Guess whether extracted text was laid out in columns.

    A PDF has no table markup at all -- only text placed at coordinates -- so
    the gutters between columns are the only evidence there is. This is a
    guess, and it is reported to the person as one.
    """
    rows = sum(1 for line in text.splitlines()
               if len(re.findall(r"\S {2,}\S", line)) >= 2)
    return rows >= 3


# ---------------------------------------------------------------- spreadsheets

# Excel's day 1 is 1900-01-01, and it wrongly believes 1900 was a leap year, so
# counting from 1899-12-30 gives the right answer for every date after Feb 1900.
SERIAL_EPOCH = datetime.date(1899, 12, 30)

# Number formats Excel ships built in that mean "this is a date".
BUILTIN_DATE_FMTS = {14, 15, 16, 17, 22, 27, 30, 36, 45, 46, 47, 50, 57, 58}


def serial_to_date(raw):
    """31027.0 -> '1984-12-11'. Returns None if it is not a plausible date."""
    try:
        n = float(raw)
    except ValueError:
        return None
    if not 1 <= n <= 2958465:                       # 1900-01-01 .. 9999-12-31
        return None
    return (SERIAL_EPOCH + datetime.timedelta(days=int(n))).isoformat()


def xlsx_date_styles(z, names):
    """Which style indices mean 'date'.

    A date of birth in a spreadsheet is not text -- it is the number 31027 with
    a display format attached. Without this lookup the whole column is
    invisible to the model, and the report comes back missing every DOB while
    looking perfectly clean.
    """
    if "xl/styles.xml" not in names:
        return set()
    xml = z.read("xl/styles.xml").decode("utf-8", "replace")
    fmts = set(BUILTIN_DATE_FMTS)
    for fid, code in re.findall(r'<numFmt[^>]*numFmtId="(\d+)"[^>]*'
                               r'formatCode="([^"]*)"', xml):
        if re.search(r"[yd]", code):                # d/m/yyyy, dd-mmm-yy, ...
            fmts.add(int(fid))
    block = re.search(r"<cellXfs[^>]*>(.*?)</cellXfs>", xml, re.S)
    out = set()
    if block:
        for i, xf in enumerate(re.findall(r"<xf\b[^>]*(?:/>|>.*?</xf>)",
                                          block.group(1), re.S)):
            m = re.search(r'numFmtId="(\d+)"', xf)
            if m and int(m.group(1)) in fmts:
                out.add(i)
    return out


def col_index(ref):
    """'B2' -> 1. Needed because Excel omits empty cells entirely: a row with
    A, B and D populated writes three <c> elements, so reading them in order
    silently slides D into C's column and every value below it is misfiled."""
    letters = re.match(r"([A-Z]+)", ref or "")
    if not letters:
        return None
    n = 0
    for ch in letters.group(1):
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def xlsx_cell(cell, strings, datestyles):
    kind = re.search(r'\bt="([^"]*)"', cell)
    kind = kind.group(1) if kind else "n"
    if kind == "inlineStr":
        body = re.search(r"<is\b[^>]*>(.*?)</is>", cell, re.S)
        return html.unescape(re.sub(r"<[^>]+>", "", body.group(1))) if body else ""
    v = re.search(r"<v[^>]*>(.*?)</v>", cell, re.S)
    if not v:
        return ""
    raw = html.unescape(v.group(1))
    if kind == "s":                       # an index into the shared string table
        try:
            return strings[int(raw)]
        except (ValueError, IndexError):
            return ""
    if kind in ("n", ""):
        st = re.search(r'\bs="(\d+)"', cell)
        if st and int(st.group(1)) in datestyles:
            return serial_to_date(raw) or raw
    return raw


def safe_name(name, fallback):
    """A sheet name that is safe to put in a filename."""
    cleaned = re.sub(r"[^\w\- ]+", "_", name or "", flags=re.U).strip()
    return cleaned[:40] or fallback


def xlsx_sheet_order(z, names):
    """[(worksheet path, display name)] in the order the tabs appear.

    The tab names live in xl/workbook.xml and point at the sheet files through
    relationship ids, so both files have to be read to know that sheet3.xml is
    the tab called "Clients".
    """
    files = sorted(n for n in names if n.startswith("xl/worksheets/")
                   and n.endswith(".xml") and "/_rels/" not in n)
    if "xl/workbook.xml" not in names:
        return [(f, os.path.splitext(os.path.basename(f))[0]) for f in files]
    rels = {}
    if "xl/_rels/workbook.xml.rels" in names:
        rx = z.read("xl/_rels/workbook.xml.rels").decode("utf-8", "replace")
        for rid, target in re.findall(r'<Relationship[^>]*Id="([^"]+)"[^>]*'
                                      r'Target="([^"]+)"', rx):
            rels[rid] = "xl/worksheets/" + target.split("/")[-1]
    wb = z.read("xl/workbook.xml").decode("utf-8", "replace")
    order = []
    for tag in re.findall(r"<sheet\b[^>]*>", wb):
        nm = re.search(r'name="([^"]*)"', tag)
        rid = re.search(r'r:id="([^"]*)"', tag)
        path = rels.get(rid.group(1)) if rid else None
        if path in files:
            order.append((path, html.unescape(nm.group(1)) if nm else path))
    # any sheet the relationships did not describe still gets read
    order += [(f, os.path.splitext(os.path.basename(f))[0])
              for f in files if f not in {p for p, _ in order}]
    return order


def xlsx_sheets(z, names):
    """Rows of an Excel sheet, with shared strings and dates resolved.

    Excel does not keep its text in the sheet. Repeated values live once in
    xl/sharedStrings.xml and each cell holds an integer pointing at it, so
    reading the sheet XML as prose produces a list of index numbers, and
    reading the string table on its own silently drops every repeat -- a name
    appearing in three rows shows up once, and the other two rows come out
    missing their name entirely.
    """
    strings = []
    if "xl/sharedStrings.xml" in names:
        raw = z.read("xl/sharedStrings.xml").decode("utf-8", "replace")
        for si in re.findall(r"<si\b[^>]*>(.*?)</si>", raw, re.S):
            strings.append(html.unescape(re.sub(r"<[^>]+>", "", si)))
    datestyles = xlsx_date_styles(z, names)
    sheets = []
    for path, name in xlsx_sheet_order(z, names):
        xml = z.read(path).decode("utf-8", "replace")
        rows = []
        for row in re.findall(r"<row\b[^>]*>(.*?)</row>", xml, re.S):
            bycol = {}
            for i, c in enumerate(re.findall(r"<c\b[^>]*(?:/>|>.*?</c>)",
                                             row, re.S)):
                ref = re.search(r'\br="([A-Z]+\d+)"', c)
                at = col_index(ref.group(1)) if ref else i
                bycol[at if at is not None else i] = \
                    xlsx_cell(c, strings, datestyles)
            width = max(bycol) + 1 if bycol else 0
            rows.append([bycol.get(i, "") for i in range(width)])
        sheets.append((name, rows))
    return sheets


def ods_sheets(content):
    """[(tab name, rows)] of an OpenDocument spreadsheet."""
    out = []
    for m in re.finditer(r"<table:table\b([^>]*)>(.*?)</table:table>",
                         content, re.S):
        nm = re.search(r'table:name="([^"]*)"', m.group(1))
        out.append((html.unescape(nm.group(1)) if nm else f"Sheet{len(out)+1}",
                    ods_rows(m.group(2))))
    return out


def ods_rows(body):
    """Rows of one OpenDocument sheet."""
    rows = []
    for row in re.findall(r"<table:table-row\b[^>]*>(.*?)</table:table-row>",
                          body, re.S):
        cells = []
        for cell in re.findall(r"<table:table-cell\b[^>]*"
                               r"(?:/>|>.*?</table:table-cell>)", row, re.S):
            # paragraph ends become spaces; every other tag is deleted, because
            # <text:span> can split a word the same way Word runs do
            txt = re.sub(r"</text:p>", " ", cell)
            txt = html.unescape(re.sub(r"<[^>]+>", "", txt))
            txt = re.sub(r"\s+", " ", txt).strip()
            rep = re.search(r'table:number-columns-repeated="(\d+)"', cell)
            n = int(rep.group(1)) if rep else 1
            # a trailing run of empties can claim a thousand columns; it gets
            # trimmed below anyway, so never expand a blank run
            cells.extend([txt] * (1 if not txt else min(n, 200)))
        while cells and cells[-1] == "":
            cells.pop()
        rows.append(cells)
    while rows and not any(c.strip() for c in rows[-1]):
        rows.pop()
    return rows


def sheet_result(sheets, excel):
    """Rows -> (text for the model, refusal, notes, grid for the output file).

    The model is given the whole sheet as one flat text, because it decides by
    context -- a card number that is caught in a full document is missed when
    its own line is handed over alone. The grid is kept separately so the
    masked copy can be written back out as a real .csv with its columns intact.
    """
    lines = []
    for name, rows in sheets:
        if len(sheets) > 1:
            lines.append(f"--- sheet: {name} ---")
        lines += [("\t".join(r)).rstrip("\t") for r in rows]
    if len(sheets) > 1:
        notes = [f"This spreadsheet has {len(sheets)} sheets "
                 f"({', '.join(n for n, _ in sheets)}). Each one is written as "
                 "its own .csv, named after the tab, with rows and columns "
                 "intact."]
    else:
        notes = ["This is a spreadsheet, so the masked copy is written as a "
                 ".csv with its rows and columns intact -- not as flattened "
                 "text."]
    if excel:
        notes.append("Dates that Excel stores as plain numbers have been read "
                     "back as dates. Without that a date-of-birth column is "
                     "invisible and the report looks clean while missing all "
                     "of them.")
    return "\n".join(l for l in lines if l.strip()), None, notes, sheets


def read_zip(path):
    """Words out of any zipped document: Word, Excel, PowerPoint, OpenDocument."""
    import zipfile
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if any(n.endswith(".iwa") or n.startswith("Index/") for n in names):
            return None, ("an Apple Pages, Numbers or Keynote file, which keeps "
                          "its text in a compressed form this cannot read. In "
                          "Pages: File > Export To > Word or PDF"), []

        if any(n.startswith("xl/worksheets/") for n in names):
            return sheet_result(xlsx_sheets(z, names), excel=True)

        content = None
        if "content.xml" in names:
            content = z.read("content.xml").decode("utf-8", "replace")
            if "<office:spreadsheet" in content:
                return sheet_result(ods_sheets(content), excel=False)

        wanted = sorted(n for n in names if n.startswith(TEXT_PARTS))
        if not wanted:
            return None, "a zip archive with no document text in it", []
        chunks, tables = [], 0
        for n in wanted:
            xml = content if (n == "content.xml" and content) else \
                  z.read(n).decode("utf-8", "replace")
            tables += sum(xml.count(m) for m in TABLE_MARKS)
            chunks.append(strip_markup(xml))

    notes = []
    if tables:
        notes.append(f"{tables} table(s) here. The cells are read one after "
                     "another, so the columns are gone.")
        notes.append(ASK_FOR_A_SCRIPT)
    return "\n".join(c for c in chunks if c), None, notes


def read_pdf(path):
    """Words out of a PDF's text layer, if it has one."""
    try:
        from pypdf import PdfReader
    except ImportError:
        return None, ('a PDF, and the PDF reader is not installed yet. Ask '
                      'Claude Code: "install pypdf in my redaction environment"'), []
    pages = PdfReader(path).pages

    # Default extraction puts every single word on its own line for some PDFs --
    # anything exported from Google Docs, for one. That is not merely ugly: it
    # destroys the context the model reads. "MRN / Health ID: BCBS-994827103"
    # arrived as eight separate lines and the health number went unrecognised,
    # while the same sentence in a .docx was caught. Layout mode keeps lines
    # whole. It is not in every pypdf version, so fall back if it is missing.
    try:
        text = "\n".join(pg.extract_text(extraction_mode="layout") or ""
                         for pg in pages)
    except Exception:
        text = ""
    if not text.strip():
        text = "\n".join(pg.extract_text() or "" for pg in pages)

    if not text.strip():
        return None, ("a PDF with no text in it -- a scan or a photograph of a "
                      "page. It needs character recognition first. Ask Claude "
                      'Code: "set up OCR I can run on scanned PDFs myself"'), []
    notes = []
    if looks_tabular(text):
        notes.append("Some of this PDF looks like it was laid out in columns. A "
                     "PDF does not record tables, only text positions, so this "
                     "is a guess -- but if there are tables, their columns are "
                     "flattened in the text below.")
        notes.append(ASK_FOR_A_SCRIPT)
    return text, None, notes


def _four(result):
    """Readers may return three parts or four; grid is None when there is none."""
    return result if len(result) == 4 else (result[0], result[1], result[2], None)


def read_text(path):
    """Return (text, refusal, notes, grid).

    Exactly one of text and refusal is set. grid is a list of rows only for
    spreadsheets, and is what lets the masked copy go back out as a .csv.
    """
    raw = open(path, "rb").read()
    if raw.startswith(b"PK\x03\x04"):
        return _four(read_zip(path))
    if raw.startswith(b"%PDF"):
        return _four(read_pdf(path))
    for magic, what in UNREADABLE:
        if raw.startswith(magic):
            return None, what, [], None
    if b"\x00" in raw[:8192]:
        return None, "a binary file, not text", [], None
    try:
        return raw.decode("utf-8"), None, [], None
    except UnicodeDecodeError:
        # a genuine text file in some other encoding: readable enough to scan
        return raw.decode("utf-8", errors="replace"), None, [], None


# ---------------------------------------------------------------- the engine

def setup_env():
    """Environment fixes that must all happen BEFORE gliner2 is imported."""
    os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")   # the Xet backend can hang

    # The model loader contacts huggingface.co on every run to see whether the
    # cached copy is current. It never sends your document -- but a tool whose
    # whole promise is "nothing leaves this computer" should not open a socket
    # at all. Once the model is on disk, forbid the network outright, so the
    # only thing this process can do is read the disk. First run still needs it.
    hub = (os.environ.get("HF_HUB_CACHE")
           or os.path.join(os.environ.get("HF_HOME")
                           or os.path.expanduser("~/.cache/huggingface"), "hub"))
    if os.path.isdir(os.path.join(hub, "models--" + MODEL.replace("/", "--"))):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")


def load_model():
    """Load the local model. Raises ImportError if the tool isn't installed."""
    setup_env()
    from gliner2 import GLiNER2          # imported after setup_env, deliberately
    return GLiNER2.from_pretrained(MODEL)


def scan(model, text):
    """Return ([(label, span), ...], milliseconds), longest span first."""
    t0 = time.perf_counter()
    res = model.extract_entities(text, LABELS, threshold=0.5)
    ms = (time.perf_counter() - t0) * 1000

    ents = res.get("entities", res) if isinstance(res, dict) else {}
    found = []
    for label, items in ents.items():
        for it in (items if isinstance(items, list) else [items]):
            s = it if isinstance(it, str) else it.get("text", "")
            if s and s in text:
                found.append((label, s))

    # longest first, so "Marianne Vachon" is masked before "Marianne"
    found.sort(key=lambda x: -len(x[1]))
    seen, uniq = set(), []
    for label, s in found:
        if s.lower() not in seen:
            seen.add(s.lower())
            uniq.append((label, s))
    return uniq, ms


def mask(s, uniq):
    """Replace every found span in one string. uniq is already longest-first."""
    for label, span in uniq:
        s = s.replace(span, f"[{label.upper()}]")
    return s


def save_masked(path, text, uniq, sheets=None):
    """Write the masked copy. Returns (list of paths, spans it could not apply).

    A spreadsheet goes back out as .csv: flattening a sheet to prose destroys
    the correspondence between a row and its columns, which is the only reason
    most of the data was in a spreadsheet at all. A workbook with several tabs
    becomes one .csv per tab -- a single file cannot hold them without
    inventing a divider that nothing downstream would understand.
    """
    stem = os.path.splitext(path)[0] + ".redacted"
    if sheets is not None:
        dests, missed, taken = [], [], set()
        for i, (name, rows) in enumerate(sheets, 1):
            out = [[mask(c, uniq) for c in row] for row in rows]
            if len(sheets) > 1:
                tag = safe_name(name, f"sheet{i}")
                while f"{stem}.{tag}.csv" in taken:      # two tabs, one filename
                    tag += f"_{i}"
                dest = f"{stem}.{tag}.csv"
            else:
                dest = stem + ".csv"
            taken.add(dest)
            # utf-8-sig: without the byte-order mark Excel mis-reads accented
            # names in a UTF-8 csv. newline="" is required by the csv module.
            with open(dest, "w", encoding="utf-8-sig", newline="") as f:
                csv.writer(f).writerows(out)
            dests.append(dest)
            # A span the model found across a cell boundary cannot be replaced
            # cell by cell, and would sit in the output unmasked. Never let
            # that pass silently.
            joined = "\n".join("\t".join(r) for r in out)
            missed += [span for _, span in uniq if span in joined]
        return dests, sorted(set(missed))

    dest = stem + ".txt"
    # newline="" or Windows turns the file's existing \r\n into \r\r\n
    open(dest, "w", encoding="utf-8", newline="").write(mask(text, uniq))
    return [dest], []


def gather(paths):
    """Split the chosen files into readable and refused, without loading a model."""
    readable, refused = [], []
    for path in paths:
        if not os.path.isfile(path):
            refused.append((path, "not a file this can find"))
            continue
        try:
            text, refusal, notes, grid = read_text(path)
        except Exception as e:                 # a corrupt zip, an unreadable disk
            refused.append((path, f"unreadable: {type(e).__name__}"))
            continue
        if refusal:
            refused.append((path, refusal))
        else:
            readable.append((path, text, notes, grid))
    return readable, refused


def format_findings(uniq):
    """The identifier list as lines, or the empty-result line."""
    if not uniq:
        return ["Found no direct identifiers.",
                "That is not the same as safe -- see the note above."]
    w = max(len(l) for l, _ in uniq)
    return [f"Found {len(uniq)} direct identifier(s):", ""] + \
           [f"  {label:<{w}}   {' '.join(s.split())}" for label, s in uniq]


# ------------------------------------------------------------------- the CLI

def cli(paths, write):
    readable, refused = gather(paths)

    for path, why in refused:
        print(f"\n{os.path.basename(path)} is {why}.\n")
        for line in REFUSAL_ADVICE:
            print(line)
    if not readable:
        sys.exit(1)

    print("\nLoading the redaction model (first run downloads it, ~1.1 GB)...")
    try:
        model = load_model()
    except ImportError:
        print("\nThe redaction tool isn't installed yet.")
        print('Ask Claude Code: "set up the local redaction tool"')
        sys.exit(1)

    for path, text, notes, grid in readable:
        if len(readable) > 1:
            print("\n" + "=" * 68)
            print(os.path.basename(path))
        for note in notes:
            print("\n! " + note)
        uniq, ms = scan(model, text)
        print(f"\nRead {len(text):,} characters in {ms:.0f} ms.")
        for line in format_findings(uniq):
            print(line)
        if write:
            dests, missed = save_masked(path, text, uniq, grid)
            for dest in dests:
                print(f"\nSaved: {dest}")
            for span in missed:
                print(f"  ! NOT masked in that file (it crosses a cell "
                      f"boundary): {span}")

    print("\n" + "-" * 68)
    for line in CAVEATS:
        print(line)
    if refused:
        print(f"\n{len(refused)} file(s) could NOT be read and were not checked.")


# ------------------------------------------------------------------- the window

def gui():
    """Pick files in a window, scan them, show the result. No terminal needed."""
    import tkinter as tk
    from tkinter import filedialog, scrolledtext, messagebox

    root = tk.Tk()
    root.withdraw()

    paths = filedialog.askopenfilenames(
        title="Choose the documents to check",
        filetypes=[("Documents", "*.txt *.md *.csv *.docx *.xlsx *.pptx "
                                 "*.odt *.ods *.odp *.pdf"),
                   ("Every file", "*.*")])
    if not paths:
        root.destroy()
        return

    readable, refused = gather(list(paths))

    # A progress window, because loading the model takes about ten seconds and
    # a silent frozen app looks broken.
    prog = tk.Toplevel(root)
    prog.title("Redact")
    status = tk.Label(prog, text="Loading the redaction model…\n"
                                 "(about ten seconds; longer the very first time)",
                      justify="left", padx=30, pady=25)
    status.pack()
    prog.update()

    results = []
    if readable:
        try:
            model = load_model()
        except ImportError:
            prog.destroy()
            messagebox.showerror(
                "Not installed yet",
                "The redaction tool isn't installed in this Python.\n\n"
                'Ask Claude Code: "set up the local redaction tool"')
            root.destroy()
            return
        for i, (path, text, notes, grid) in enumerate(readable, 1):
            status.config(text=f"Checking {i} of {len(readable)}…\n"
                               f"{os.path.basename(path)}")
            prog.update()
            uniq, ms = scan(model, text)
            results.append((path, text, uniq, ms, notes, grid))
    prog.destroy()

    # ---- build the report
    out = []
    chosen = len(readable) + len(refused)
    out.append(f"{chosen} file(s) chosen — {len(readable)} checked, "
               f"{len(refused)} could not be read.")
    if refused:
        out += ["", "!" * 68,
                "COULD NOT BE READ — THESE WERE NOT CHECKED AT ALL:", ""]
        for path, why in refused:
            out.append(f"  {os.path.basename(path)} — {why}")
        out += ["", "!" * 68, ""] + REFUSAL_ADVICE
    for path, text, uniq, ms, notes, grid in results:
        out += ["", "=" * 68, os.path.basename(path), "=" * 68]
        for note in notes:
            out += ["", "! " + note]
        out += ["", f"Read {len(text):,} characters in {ms:.0f} ms."] + \
               format_findings(uniq)
    out += ["", "-" * 68] + CAVEATS
    report = "\n".join(out)

    # ---- show it
    win = tk.Toplevel(root)
    win.title("Redact — what was found")
    win.geometry("880x660")
    win.protocol("WM_DELETE_WINDOW", root.destroy)

    banner = tk.Label(win, text=WINDOW_WARNING, justify="left", anchor="w",
                      wraplength=840, padx=14, pady=12)
    banner.pack(fill="x")
    tk.Frame(win, height=1, bg="#999999").pack(fill="x")

    box = scrolledtext.ScrolledText(win, wrap="none", font="TkFixedFont",
                                    padx=10, pady=8)
    box.insert("1.0", report)
    box.configure(state="disabled")
    box.pack(fill="both", expand=True)

    def do_masked():
        try:
            saved = [save_masked(p, t, u, g) for p, t, u, _, _, g in results]
        except OSError as e:
            messagebox.showerror("Could not save", str(e))
            return
        msg = "Masked copies:\n\n" + "\n".join(
            os.path.basename(d) for ds, _ in saved for d in ds)
        missed = [sp for _, m in saved for sp in m]
        if missed:
            msg += ("\n\nNOT masked, because they cross a cell boundary — "
                    "fix these by hand:\n  " + "\n  ".join(missed))
        msg += ("\n\nSpreadsheets keep their rows and columns as .csv. "
                "Everything else is plain text. Fonts, colours and formulas "
                "are not kept: these are working files, not replacements for "
                "the originals.")
        messagebox.showinfo("Saved", msg)

    def do_report():
        dest = filedialog.asksaveasfilename(
            title="Save the report — it will contain the identifiers",
            defaultextension=".txt", initialfile="redaction-report.txt")
        if dest:
            open(dest, "w", encoding="utf-8", newline="").write(report)

    bar = tk.Frame(win, padx=10, pady=10)
    bar.pack(fill="x")
    if results:
        tk.Button(bar, text="Save masked copies",
                  command=do_masked).pack(side="left")
        tk.Button(bar, text="Save this report…",
                  command=do_report).pack(side="left", padx=8)
    tk.Button(bar, text="Close", command=root.destroy).pack(side="right")

    # come to the front: launched from an app bundle, Tk can open behind Finder
    win.lift()
    win.attributes("-topmost", True)
    win.after(400, lambda: win.attributes("-topmost", False))
    root.mainloop()


def main():
    # Windows consoles often default to a legacy codepage (cp1252), and gliner2
    # prints an emoji in its own startup banner -- which crashes the whole run
    # before it reads anything. Force UTF-8 out regardless of the platform.
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

    argv = sys.argv[1:]
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return
    paths = [a for a in argv if not a.startswith("-")]
    if paths:
        cli(paths, "--write" in argv)
        return
    try:
        gui()
    except ImportError:
        # stderr, NOT stdout. Launched from Redact.app the applet discards
        # stdout, and the dialog the person sees then reads only "The command
        # exited with a non-zero status" -- worse than useless. Whatever goes
        # to stderr reaches that dialog verbatim.
        sys.stderr.write(
            "This copy of Python cannot open a window: tkinter is missing.\n"
            "\n"
            "  macOS, Python from Homebrew:  brew install python-tk\n"
            "  Debian or Ubuntu:             sudo apt install python3-tk\n"
            "  Windows:                      install Python from python.org,\n"
            "                                which always includes it\n"
            "\n"
            "Or skip the window and name the files in a terminal:\n"
            f"  {sys.executable} {os.path.abspath(__file__)} myfile.docx\n")
        sys.exit(1)


if __name__ == "__main__":
    main()
