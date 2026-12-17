---
name: add
description: >-
  Use when the person wants a binder in the remember room to take in one document, or
  wants a new binder made: "add this to the binder", "remember this document", "put
  the bylaws in governance", "make a binder for funders". Typed as /add BINDER FILE,
  or /add FILE when there is one binder, or /add BINDER to make a binder. Reads the
  document, proposes a note that maps it and the notes it changes, writes only after
  a yes, and keeps the index and the log. Does not answer questions (use /ask) and
  never changes a document in sources/.
---

# Add

Make the binder remember one document: a note in wiki/ that says what the document
is, where everything in it is, and what the person added, written only after the
person has read the proposal, with the index and the log kept current. A note is a
map of the document, not a copy of it; the document is read whenever a claim from it
is made. Nothing in sources/ is ever edited, renamed, moved or deleted.

## Steps
1. Read references/remember-binder.md whole: the shape every binder follows.
2. Name the binder. Binders are the folders inside rooms/remember/, one per body of
knowledge. If there is no binder yet, the first word after the command is the name
of the first one. If the first word is a binder's name, that is the binder and the
rest is the file. If there is one binder and the first word is not a binder's name,
use that binder and take everything typed as the file, except when what was typed is
a single word with no file extension that matches no file in that binder's sources/:
then it is the name of a new binder. If there are several binders and none is named,
list them and stop. A new binder's name, a binder typed with no file, or a binder
whose index.md does not open with what it holds, goes to step 3; otherwise to step 4.
3. Set the binder up, showing nothing but the question. If a binder already exists
and the name came from a single word that could have been one of its files, ask
first, in one line: "Make a binder called BINDER?" and stop on a no. If the folder
does not exist, create rooms/remember/BINDER/ with sources/, wiki/, index.md and
log.md in the shape the shared file gives, without describing them. If index.md
does not open with what the binder holds, ask, in these words: "What does this
binder hold, in one or two lines? Choose one of these, change it, or write your
own:" followed by the shared file's examples, one per line, and wait. Write the
answer as the opening lines of index.md, with the organization's name from the "Who
we are" line of AI-base/CLAUDE.md, above the two tables. Then say, in one line, the
path of the index. If no file was typed, stop here; otherwise go on.
4. Read the binder's index.md whole, then the whole document named, looked for in
the binder's sources/. If it is not there, or two files match, say so and stop. If
it cannot be read, name it, say so and stop. Never work from part of a document.
5. Read every note in wiki/ whose document could make claims about the same
specific things as this one (the same fund, clause, agreement, program or decision),
each whole; the shared file says what touching is.
6. Run the date command for today's date. If it fails, ask for the date.
7. Draft the document note in the shape the shared file gives: the fixed core first
(title; source file; the kind, what the document is in a word or two; the date the
document states, or "no date stated"; current or superseded; written, today's date;
a summary of three to six lines of prose, uncited), then "Contents:", the document's
own headings in its own order, one line each, with the section number or the page
and a few words on what is there, to the depth the document's own table of contents
goes, or its top two levels when it has none; only when that would pass about a
hundred lines, one level less deep, said in the proposal. Then "From us:", for what
the person knows that the document does not say, each line cited to the person and
the date, in the shape the shared file gives; empty until the person adds something.
One line per heading, one line per claim; an explanation belongs in the document,
not in the note; the note is as long as the headings make it. If this document
replaces one already in the binder (a newer version, a renewal), say so.
8. Draft the changes to existing notes. A document touches a note when it makes a
claim about the same specific thing as that note's document, the same fund, clause,
agreement, program or decision, so that it changes, continues, confirms or
contradicts a claim there, or is a version of, or a report on, that document; same
binder or same kind of document is not touching. For each note touched: the line as
it stands and the line as it would read, with the citation, and a Related line in
both notes, the new one and the touched one, naming in a few words the thing the two
share, in the shape the shared file gives; a Related line that cannot name the thing
is not written. If the document replaces one already in the binder, the replaced
document's note is touched: its status line becomes "superseded by <this file>",
and its index line changes the same way; both are drafted here so the proposal
shows them. Where the document contradicts a note, reread the passage the note
cites before deciding, and quote both lines in the proposal, the note's and the
document's; do not resolve it silently.
9. Show the proposal: the document note in full; each change to an existing note;
the index lines that would be added or changed; the log line; and last one line
saying what was read (the index, the document, the notes by title) and which notes
were read and left unchanged. Then stop and wait. Write nothing until the person
says yes. A correction typed in the chat goes into the proposal, which is shown
again whole: if it says the proposal misread the document, the line changes; if it
adds what the person knows and the document does not say, it goes under "From us",
cited to the person and today's date.
10. On a yes: write the note to wiki/ under the source file's name with its
extension replaced by .md (the whole file name plus .md when another source differs
only by its extension); apply the changes to the existing notes; add or change the
index lines, one line per source and one per note, nothing longer; append one line
to log.md. If a document was superseded, mark its index line superseded, change the
status line of its own note to "superseded by <file>", and ask the person to move
the old file into sources/superseded/ by hand.
11. Check the index against the binder: every note in wiki/ has an index line,
every index line names a file that exists, and every Related line in the notes you
touched points to a file that exists. Report anything that does not, and fix index
lines on a yes.
12. Say what was written and where to open it, in three lines: the note's path, the
notes changed, the index and log lines added.

## Rules
- Never edit, rename, move or delete anything in sources/. Write only in wiki/,
index.md and log.md of the named binder.
- Write nothing before the person has said yes to what was shown. The two exceptions
are a binder's empty folders, index and log, and the index's opening lines written
from the person's own answer; neither holds anything the person has not typed or
the shape file does not fix.
- Every claim in a note comes from the document or from the person, never from
anywhere else: a Contents line and a topic note's claim cite the heading as the
document writes it, with the page where there are pages (in a document note the file
is its Source line); a From us line is cited to the person's name and the date; a
document note's Summary is prose on what the document is, with no citations, its
facts located by the Contents lines.
- A note is a map, not a copy: one line per heading, one line per claim.
- One document per run unless the person names a folder; then one proposal per
document, in turn.
- Index lines are one line each; a note is as long as its document's headings make
it, one line each. The index and the log are changed one line at a time: add or
change the lines the step names and leave every other line as it stands; never
rewrite or reformat the file.
- A contradiction is shown with both lines quoted; the person decides which stands.

## Troubleshooting
- The document is a scan or an image with no text: say so and stop; the person
brings a text version.
- The person answers "the examples" or "the first one" to a question: take those
examples as the answer, in full, and go on.
- The document has no headings: the Contents lines follow its parts as a reader
would name them, each with its page.
- The Contents would pass about a hundred lines: go one level less deep, and say so
in the proposal.
- Two notes could be the one this document touches: name both and ask.
- The index is out of step with wiki/ before the run: say so in the proposal and
include the repairs in it.
- The person says no to "Make a binder called X?": ask for the file name with its
extension, and go on from step 4.

## Done looks like
One new file in rooms/remember/BINDER/wiki/, the notes it touched changed as
proposed, one line per item added or changed in index.md, one line appended to
log.md, and a three-line message saying where each is; or, for a binder being set
up, its folders and its index opened with the person's answer. Nothing in sources/
changed.
