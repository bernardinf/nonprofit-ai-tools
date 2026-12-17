---
name: map-workspace
description: >-
  Use when the person wants a map of their workspace, or asks where something is
  kept or where a new thing should go: "map my files", "where did I put", "where do
  the sign-in sheets go", "what is in this folder". Typed as /map-workspace to draw or
  refresh the map of AI-base, a web page with a tree one can fold, unfold and search,
  and its plain-text twin in references/; /map-workspace FOLDER to map another folder;
  /map-workspace QUESTION to find a thing from the map and check it is there. Reads folder
  and file names, kinds, counts and dates, not what documents say. Never moves,
  renames or deletes a file.
---

# Map the workspace

A map of the workspace a person can look at, read, correct and hand to whoever comes
next: a tree of the folders, colour-coded by what each level means, with what each
folder holds, what belongs there, what does not and where it goes instead, and where
each kind of thing is kept. Made from names, not contents. Nothing is moved.

## Steps
1. Read what was typed after the command. Nothing: map AI-base, the folder this
session opened in; the data file is .claude/skills/map-workspace/maps/file-map.json and the
page and its twin are references/file-map.html and .md. A path to a folder: map that
folder; the files are file-map-NAME.json, .html and .md in the same places, NAME
being the folder's own name in lower case. Anything else: it is a question; go to
Finding.
2. Read the existing .md twin if there is one, whole, for what the person corrected
last time and for their "Our notes" section, which the script keeps word for word.
3. Read AI-base/CLAUDE.md for the map of rooms it gives, and the description of each
skill in .claude/skills/, so that what a folder is for is said the way the person
already says it.
4. List the folders and files. Go two levels down from the folder mapped, and one
level more inside rooms/; folders deeper than that are counted, not listed. Skip
hidden folders (names starting with a dot) except .claude/skills, listed as one
entry, the skills. For each folder listed: the number of files in it and below, the
date of the newest file, and the kinds of file in plain words (notes, PDFs,
spreadsheets, images, code). Name a file only where a folder holds one or two;
otherwise say the kinds and the count. Inside AI-base, a file whose name says nothing
of what it is may be opened to its first lines, to say what kind of document it is,
and no more; outside AI-base it is listed as "unclear from the name".
5. Write the proposal in the chat, in plain words, folder by folder: what it holds,
what belongs, what does not and where instead, what looks out of place, and what
each level of the tree means (the shape below; for a folder other than AI-base,
draft the level names from the folder's own shape, one short phrase each). End with
the lines the house map does not have for the folders it does not name, written as
the map's own lines, for the person to paste into AI-base/CLAUDE.md by hand if they
agree; until they do, those entries are marked proposed. Say what was read and what
was not. Stop and wait for the person's yes, or their corrections, which go in as
said.
6. On yes: if the data file already exists, rename it to file-map-previous.json in
the same folder, so the script can say what changed since. Write the data file (the
shape is at the top of .claude/skills/map-workspace/scripts/render_map.py) and run, from
AI-base:
   python .claude/skills/map-workspace/scripts/render_map.py .claude/skills/map-workspace/maps/file-map.json
   The script draws the page and writes the .md twin into references/, carrying "Our
   notes" over from the old twin. Never write the .html or the .md by hand.
7. Say where the page is and how to open it: double-click file-map.html in the file
manager, or drag it onto a browser window. Say that "Our notes" at the end of
file-map.md is theirs to write in a text editor, that a note line starting with a
folder's path shows on that folder's card, and that /map-workspace keeps the section.

## The map's shape
- Levels: one line per depth of the tree, top first, saying what that level means.
For AI-base: the workspace; the four kinds of thing at its root (the house rules, the
shared knowledge, the skills, the rooms) and any project folder beside them; one
kind of work, a room or a project; the stages inside a room.
- One entry per folder: its path; its kind (rules, shared, skills, rooms, room,
binder, stage, project, or other when the house map does not name it); what it
holds in a few words, from the house map, a skill's description, or the names; the
count, the newest date and the kinds; "Belongs here" and "Not here", the latter
naming where such a thing goes instead; a flag when something in it looks out of
place. Where the house map or a skill's rules say what belongs, that is the line;
where nothing says, the line is marked proposed.
- Where things are: one line per kind of thing the names show, pointing to its
folder. Then what a nonprofit usually keeps and the names do not show, as not found,
with no folder proposed.
- Looks out of place: each file or folder whose place does not match what belongs
there, with why and where it would go. The person moves by hand, or not.
- Our notes: the person's own lines, kept word for word across refreshes.

## Finding
1. Read the .md twin whole. If there is none, say so and offer to make it.
2. Find the entry or the Where-things-are line that answers the question, and check
the folder: list it and confirm the thing is there. Answer with the path, and with
the page opened on it: references/file-map.html#PATH, PATH as the map writes it,
for example references/file-map.html#rooms/remember/governance/.
3. If the map does not say, or the folder no longer holds it, search the mapped
folder's names for it. Found: answer with the path and offer to refresh the map.
Not found: say so, name the folder the map says such a thing belongs to, and offer
to refresh.
4. A question about what the thing says is not this skill's: name the file and the
skill that reads such files, if there is one.

## Rules
- Names, folders, dates, counts and kinds only. The map never holds a person's name
taken from inside a file, nor a sentence from inside a file. A file whose name is a
person's name is listed as "a named file" with its kind.
- Never move, rename, copy or delete a file, except the skill's own data file,
renamed to keep the previous map. A thing out of place is a line in the map for
the person to act on.
- Write only after the proposal was read and accepted. Write only the data file, in
the skill's maps folder; the script writes the page and the twin. "Our notes" is
never rewritten.
- The house map and the skills' rules say what belongs where; the skill repeats
them. Where nothing says, the line is marked proposed.
- Hidden folders are skipped, except the skills. Folders deeper than the depth
mapped are counted into their parent, not listed.
- A folder outside AI-base is mapped only when the person names it.
- The page uses nothing from the internet: no fonts, no scripts. It can be opened
offline and sent to a colleague as one file.

## Troubleshooting
- The script fails: say the error as printed; the usual cause is a comma or a quote
missing in the data file, fix it and run again. Python is installed by onboarding.
- More than about forty folders would be listed: propose mapping one level less,
and say so. On the page, a workspace of more than forty folders opens with the
third level folded, a faint + on each folded folder saying how many are inside.
- A folder's purpose is not in the house map and its names say nothing: say so in
the entry, "unclear from the names", and ask in the proposal.
- The map is older than the folders: refreshing marks what is new and what is gone
since the previous map; when answering a question from a map older than a month,
say its date and offer to refresh.
- The person asks to move the files the map flags: name the folders and say that
moving is done by hand in the file manager, or by a later skill made for it.
- On a touchscreen: a tap on a folder opens its card, a second tap folds or unfolds
it, a tap elsewhere closes the card. The page also prints, everything unfolded.

## Done looks like
references/file-map.html, a page with the tree, every folder listed once with its
count, a card on each with what it holds, "Belongs here" and "Not here", the flags
and the person's notes, a search line, the where-things-are list and the notes
folded below; references/file-map.md saying the same in plain text with the
person's notes untouched; the data file in the skill's maps folder and, after a
refresh, the previous one beside it; no file moved. Or a question answered with a
path that was checked in the folder and the page's address opened on it.
