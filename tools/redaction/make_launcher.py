#!/usr/bin/env python3
"""Make a double-clickable launcher for redact.py, so nobody needs a terminal.

    <your redaction python> make_launcher.py

Run it ONCE, using the same Python that has the redaction tool installed --
that is the interpreter it bakes into the launcher. It writes, next to
redact.py:

    Redact.app    on macOS   (double-click, or drag to the Dock)
    Redact.bat    on Windows (double-click, or right-click > Send to > Desktop)
    Redact.sh     on Linux

The launcher is three lines of shell with two file paths in it. It touches
nothing else: no network, no documents, no settings. Asking Claude Code to run
this for you is safe -- it involves no document -- unlike asking it to run
redact.py itself, which would send your file and its findings to a cloud
service. See redact.py's own notes.
"""
import sys, stat, subprocess, shutil, pathlib

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = HERE / "redact.py"

# NOT .resolve(). Inside a virtual environment, bin/python is a symlink to the
# base interpreter, and resolving it throws the environment away -- the launcher
# then points at a Python with no gliner2 in it and the app opens only to say it
# is not installed. sys.executable is already absolute; leave it alone.
PY = pathlib.Path(sys.executable)


def verify(runner):
    """Check the interpreter we actually wrote into the launcher, not this one."""
    try:
        r = subprocess.run([str(runner), "-c", "import gliner2, tkinter"],
                           capture_output=True, text=True, timeout=180)
    except (OSError, subprocess.SubprocessError) as e:
        return f"could not be run ({type(e).__name__})"
    if r.returncode != 0:
        last = (r.stderr or "").strip().splitlines()
        return last[-1] if last else "exited non-zero"
    return None


def _as(path):
    """A path as an AppleScript string literal."""
    return '"' + str(path).replace("\\", "\\\\").replace('"', '\\"') + '"'


def make_app():
    """A real .app bundle, built with osacompile.

    The obvious approach -- a bundle whose CFBundleExecutable is a /bin/sh
    script -- looks like it works and then asks the user to install Rosetta.
    macOS reads the architecture out of the executable's Mach-O header, and a
    text script has no header at all, so no native slice is found. osacompile
    produces a bundle whose executable is Apple's own applet binary, which is
    native on both Apple silicon and Intel. Do not "simplify" this back to a
    shell script.
    """
    app = HERE / "Redact.app"
    src = HERE / "_redact_launcher.applescript"
    src.write_text(
        "-- Written by make_launcher.py. Opens the redaction tool's window.\n"
        "on run\n"
        # the default AppleScript timeout is two minutes; the window may be
        # open far longer than that while someone reads the results
        "\twith timeout of 86400 seconds\n"
        "\t\tdo shell script quoted form of " + _as(PY) +
        ' & " " & quoted form of ' + _as(SCRIPT) + ' & " > /dev/null"\n'
        "\tend timeout\n"
        "end run\n", encoding="utf-8")
    if app.exists():
        shutil.rmtree(app)
    r = subprocess.run(["osacompile", "-o", str(app), str(src)],
                       capture_output=True, text=True)
    src.unlink(missing_ok=True)
    if r.returncode != 0:
        sys.exit("osacompile failed:\n" + (r.stderr or r.stdout))
    return app


def make_bat():
    # pythonw.exe runs with no console window at all; plain python.exe would
    # leave a black box open behind the picker.
    runner = PY.with_name("pythonw.exe")
    if not runner.exists():
        runner = PY
    bat = HERE / "Redact.bat"
    with open(bat, "w", encoding="utf-8", newline="\r\n") as f:
        f.write("@echo off\n"
                f'start "" "{runner}" "{SCRIPT}"\n')
    return bat


def make_sh():
    sh = HERE / "Redact.sh"
    with open(sh, "w", encoding="utf-8", newline="\n") as f:
        f.write("#!/bin/sh\n" f'exec "{PY}" "{SCRIPT}"\n')
    sh.chmod(sh.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return sh


def main():
    if not SCRIPT.is_file():
        sys.exit(f"redact.py is not next to this script (looked in {HERE}).")
    made = {"darwin": make_app, "win32": make_bat}.get(sys.platform, make_sh)()
    print(f"Made: {made}")
    print(f"  it runs: {PY}")
    print(f"  on:      {SCRIPT}")

    # On Windows the launcher calls pythonw.exe, so verify that one.
    runner = PY.with_name("pythonw.exe") if sys.platform == "win32" else PY
    if not runner.exists():
        runner = PY
    exe = made / "Contents" / "MacOS" / "applet" if sys.platform == "darwin" else None
    if exe and exe.exists():
        arch = subprocess.run(["file", "-b", str(exe)], capture_output=True,
                              text=True).stdout.strip()
        print(f"  native:   {arch[:70]}")

    bad = verify(runner)
    if bad:
        # Delete it. Whoever ran this was probably told to paste a sentence and
        # let an assistant do the work, so they may never read the line below --
        # and an icon that fails when clicked is worse than no icon at all.
        if made.is_dir():
            shutil.rmtree(made, ignore_errors=True)
        else:
            made.unlink(missing_ok=True)
        print(f"\n!! The launcher will NOT work as written: {bad}")
        print(f"   Removed {made.name} again rather than leave you an icon")
        print("   that fails when you click it.")
        print("   Re-run make_launcher.py using the Python from your redaction")
        print("   environment -- the one that has gliner2 installed.")
        sys.exit(1)
    print("  verified: that interpreter can import gliner2 and tkinter")
    if sys.platform == "darwin":
        print("\nDouble-click it in Finder, or drag it onto the Dock.")
        print("\nIf macOS ever offers to install Rosetta for this app, do NOT")
        print("accept -- it means the launcher was built wrongly. Say Not Now")
        print("and run make_launcher.py again.")
    elif sys.platform == "win32":
        print("\nDouble-click it, or right-click > Send to > Desktop (create")
        print("shortcut) to keep it somewhere easy.")
    else:
        print("\nMark it executable in your file manager if double-click does")
        print("nothing; some desktops need a .desktop file instead.")


if __name__ == "__main__":
    main()
