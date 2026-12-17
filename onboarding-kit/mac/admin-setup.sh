#!/bin/sh
# admin-setup.sh  -  the onboarding kit, Part 1, Mac.
# Run once, in the everyday (administrator) account, in a Terminal window.
# It brings this Mac to the state the kit needs and writes what it found to
# admin-report.txt beside itself. It asks for your administrator password, in this
# window, when an install needs it. Safe to run again: every step checks first.
#
#   1. Checks the AI-land account, which you made by hand in System Settings:
#      it must exist and must not be an administrator.
#   2. Apple's command line developer tools (Git comes with them).
#   3. Python 3.14 from python.org, for every account, with pypdf, openpyxl,
#      python-docx and python-pptx.
#   4. Your home folder closed to other accounts.
#   5. /Users/Shared/Handoff, open in both directions, with the kit's files in it.
#
# Nothing is deleted. Nothing outside these five items is changed.

ACCOUNT="${AI_ACCOUNT:-AI-land}"
HERE="$(cd "$(dirname "$0")" && pwd)"
REPORT="$HERE/admin-report.txt"
echo "admin-setup report, $(date '+%Y-%m-%d %H:%M'), account $ACCOUNT, home $HOME" > "$REPORT"
say() { printf '%-5s %s\n' "$1" "$2" | tee -a "$REPORT"; }

# ---- 1. The account -----------------------------------------------------------
if id "$ACCOUNT" >/dev/null 2>&1; then
  # Asked of the account itself, by its groups: the list of administrators holds
  # short names (ai-land), which need not be spelled as the account was named.
  if id -Gn "$ACCOUNT" | tr ' ' '\n' | grep -qx admin; then
    say FAIL "The account $ACCOUNT is an administrator. In System Settings, Users & Groups, click the i beside it and turn off 'Allow this user to administer this computer'."
  else
    say OK "Account $ACCOUNT exists, is a standard user, and is not an administrator."
  fi
else
  say FAIL "There is no account named $ACCOUNT. Make it first: System Settings, Users & Groups, Add User, New Account set to Standard, named $ACCOUNT. Then run this script again."
fi

# ---- 2. The developer tools (Git) -----------------------------------------------
if ! xcode-select -p >/dev/null 2>&1 || [ ! -x "$(xcode-select -p)/usr/bin/git" ]; then
  echo "Asking Apple for the command line developer tools. A dialog opens, often BEHIND"
  echo "other windows: click Install, then Agree. Well over a gigabyte; this waits."
  xcode-select --install 2>/dev/null
  i=0
  while [ $i -lt 240 ]; do
    if xcode-select -p >/dev/null 2>&1 && [ -x "$(xcode-select -p)/usr/bin/git" ]; then break; fi
    sleep 15; i=$((i+1))
  done
fi
if xcode-select -p >/dev/null 2>&1 && [ -x "$(xcode-select -p)/usr/bin/git" ]; then
  say OK "Developer tools installed: $(git --version)"
else
  say FAIL "The developer tools are not installed yet. Find the dialog, click Install and Agree, wait for it to finish, then run this script again."
fi

# ---- 3. Python 3.14 for every account, and the four libraries --------------------
PY=/Library/Frameworks/Python.framework/Versions/3.14/bin/python3
if [ ! -x "$PY" ]; then
  echo "Installing Python 3.14 from python.org. Your administrator password is asked here."
  PKG="/tmp/python-3.14-macos11.pkg"
  if curl -fsSL "https://www.python.org/ftp/python/3.14.10/python-3.14.10-macos11.pkg" -o "$PKG"; then
    sudo installer -pkg "$PKG" -target / >/dev/null
  fi
fi
if [ -x "$PY" ]; then
  say OK "Python for every account: $("$PY" --version)"
  "$PY" -m pip install --quiet pypdf openpyxl python-docx python-pptx
  LOC="$("$PY" -s -m pip show pypdf 2>/dev/null | grep '^Location:')"
  case "$LOC" in
    *"/Library/Frameworks/Python.framework"*) say OK "The four libraries are installed for every account. $LOC" ;;
    *) sudo "$PY" -m pip install --quiet pypdf openpyxl python-docx python-pptx
       LOC="$("$PY" -s -m pip show pypdf 2>/dev/null | grep '^Location:')"
       case "$LOC" in
         *"/Library/Frameworks/Python.framework"*) say OK "The four libraries are installed for every account. $LOC" ;;
         *) say FAIL "The libraries are not inside /Library/Frameworks/Python.framework. pip reports: $LOC" ;;
       esac ;;
  esac
else
  say FAIL "Python 3.14 is not installed. Download the macOS installer for version 3.14 from python.org, run it accepting every default, then run this script again."
fi

# ---- 4. The home folder, closed to other accounts --------------------------------
chmod go-rx "$HOME"
case "$(ls -ld "$HOME")" in
  drwx------*) say OK "Your home folder is closed to other accounts." ;;
  *) say FAIL "Your home folder is still readable by other accounts: $(ls -ld "$HOME")" ;;
esac
say NOTE "Anything you keep in /Users/Shared, outside Handoff, is readable by every account."

# ---- 5. Handoff, with the kit's files ---------------------------------------------
mkdir -p /Users/Shared/Handoff && chmod 777 /Users/Shared/Handoff
# The script copies what sits beside it, in the folder the zip was unzipped into: the
# two inner zips, the guide, the setup file for Claude and Start here. It refuses to
# copy from a folder that holds a person's other files.
COPIED=""
GUIDE=0
LOOSE=0
case "$(basename "$HERE")" in Downloads|Desktop|Documents) LOOSE=1 ;; esac
[ "$HERE" = "$HOME" ] && LOOSE=1
if [ "$LOOSE" -eq 0 ]; then
  for f in "$HERE"/*; do
    [ -f "$f" ] || continue
    n="$(basename "$f")"
    case "$n" in admin-*|onboarding-kit*.zip) continue ;; esac
    if cp "$f" /Users/Shared/Handoff/ && chmod a+r "/Users/Shared/Handoff/$n"; then
      COPIED="$COPIED $n"
      xattr -d com.apple.quarantine "/Users/Shared/Handoff/$n" 2>/dev/null   # the mark a download carries, which makes the Mac refuse to open it
      case "$n" in *.command) chmod a+rx "/Users/Shared/Handoff/$n" ;; esac
      case "$n" in
        "Onboarding kit"*.pdf) GUIDE=1 ;;
      esac
    fi
  done
fi
case "$(ls -ld /Users/Shared/Handoff)" in
  drwxrwxrwx*)
    if [ "$LOOSE" -eq 1 ]; then
      say FAIL "This script is loose in $HERE, among your other files, so nothing was copied to Handoff. Put it back in the folder that unzipping made, with starter.zip and redaction-tool.zip, and run it again from there."
    elif [ ! -f "$HERE/starter.zip" ] || [ ! -f "$HERE/redaction-tool.zip" ]; then
      say FAIL "Handoff exists, but starter.zip or redaction-tool.zip was not beside this script. Copied:$COPIED"
    else
      say OK "Handoff exists, is open in both directions, and holds:$COPIED"
      [ "$GUIDE" -eq 1 ] || say NOTE "The guide (Onboarding kit, a PDF) was not beside this script. You need it in the new account: copy it into /Users/Shared/Handoff before you switch accounts."
    fi ;;
  *) say FAIL "Handoff is not open in both directions: $(ls -ld /Users/Shared/Handoff)" ;;
esac

echo "END" >> "$REPORT"
echo
echo "Finished. The report is in admin-report.txt. Go back to Claude and say: done."
