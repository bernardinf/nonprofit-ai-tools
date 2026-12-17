#!/bin/sh
# Start here  -  the onboarding kit, Part 2, Mac.
# Double-click it once, in the AI-land account, where the setup script left it:
# /Users/Shared/Handoff. It makes the AI-base folder in this account's home folder,
# moves the kit's files from Handoff into it and the guide onto the Desktop,
# makes a Local Models folder beside it, and removes itself. It changes nothing else.

HERE="$(cd "$(dirname "$0")" && pwd)"
ME="$(basename "$0")"

if [ "$HERE" != "/Users/Shared/Handoff" ]; then
  echo "This file does its work later, in the new account."
  echo "The setup script copies it to the Handoff folder; you run it from there"
  echo "after you switch to the new account. Nothing was changed."
  exit 1
fi
if id -Gn | tr ' ' '\n' | grep -qx admin; then
  echo "This account is an administrator of this computer, so it is not the new"
  echo "account. Switch to the new account, and run this file there."
  echo "Nothing was changed."
  exit 1
fi

mkdir -p "$HOME/AI-base" "$HOME/Local Models"
# The guide is for the person, not for Claude: it goes on the Desktop.
# Files are copied and then removed, not moved: a moved file would still belong to
# the account that put it in Handoff, and this account could not change it.
GUIDE=""
for f in "$HERE"/*.pdf; do
  [ -f "$f" ] || continue
  if cp "$f" "$HOME/Desktop/" 2>/dev/null; then rm -f "$f"; GUIDE=Desktop; fi
done
for f in "$HERE"/*; do
  [ -f "$f" ] || continue
  [ "$(basename "$f")" = "$ME" ] && continue
  case "$f" in *.pdf) [ -z "$GUIDE" ] && GUIDE=AI-base ;; esac
  if cp "$f" "$HOME/AI-base/"; then rm -f "$f"; fi
done

echo
echo "Done. AI-base is in your home folder and holds:"
ls "$HOME/AI-base"
echo
case "$GUIDE" in
  Desktop) echo "The guide is on your Desktop." ;;
  AI-base) echo "The guide could not be put on your Desktop, so it is in AI-base." ;;
esac
echo "Go back to the guide. You can close this window."
open "$HOME/AI-base"
rm -f "$HERE/$ME"
