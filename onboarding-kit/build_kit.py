#!/usr/bin/env python3
"""Package the onboarding kit: dist/onboarding-kit-windows.zip and -mac.zip.

Each kit holds, at its top level: the admin script, the Start here file,
workspace-setup.md, starter.zip (the skills repurpose, audience and
map-workspace), redaction-tool.zip (tools/redaction, in a folder named
redaction-tool) and the guide, as a PDF if one sits beside the Markdown guide.
"""
import io
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DIST = os.path.join(ROOT, "dist")
STARTER_SKILLS = ["repurpose", "audience", "map-workspace"]
REDACTION_FILES = ["redact.py", "selftest.py", "make_launcher.py", "practice-note.txt"]


def zip_bytes(entries):
    """entries: list of (path inside the zip, file on disk) -> bytes of a zip."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for arc, src in entries:
            z.write(src, arc)
    return buf.getvalue()


def starter_zip():
    entries = []
    for skill in STARTER_SKILLS:
        base = os.path.join(ROOT, "skills", skill)
        for folder, _, files in os.walk(base):
            for name in sorted(files):
                if name.endswith(".pyc"):
                    continue
                src = os.path.join(folder, name)
                arc = os.path.relpath(src, os.path.join(ROOT, "skills")).replace(os.sep, "/")
                entries.append((arc, src))
    return zip_bytes(entries)


def redaction_zip():
    base = os.path.join(ROOT, "tools", "redaction")
    return zip_bytes([("redaction-tool/" + n, os.path.join(base, n)) for n in REDACTION_FILES])


def build(system, admin, start):
    guide = os.path.join(HERE, f"Onboarding kit - {system}")
    out = os.path.join(DIST, f"onboarding-kit-{system.lower()}.zip")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        sub = os.path.join(HERE, system.lower() if system == "Windows" else "mac")
        z.write(os.path.join(sub, admin), admin)
        z.write(os.path.join(sub, start), start)
        z.write(os.path.join(HERE, "workspace-setup.md"), "workspace-setup.md")
        z.writestr("starter.zip", starter_zip())
        z.writestr("redaction-tool.zip", redaction_zip())
        if os.path.isfile(guide + ".pdf"):
            z.write(guide + ".pdf", os.path.basename(guide) + ".pdf")
        else:
            z.write(guide + ".md", os.path.basename(guide) + ".md")
            print(f"NOTE  no PDF of the {system} guide: packed the Markdown guide, "
                  "which Start here leaves in AI-base instead of on the Desktop.")
    print(f"OK    {os.path.relpath(out, ROOT)}")


def main():
    os.makedirs(DIST, exist_ok=True)
    build("Windows", "admin-setup.ps1", "Start here.cmd")
    build("Mac", "admin-setup.sh", "Start here.command")
    return 0


if __name__ == "__main__":
    sys.exit(main())
