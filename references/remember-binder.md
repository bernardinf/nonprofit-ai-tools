# How a remember binder is kept

Contents: the layers; the document note; the topic note; links between notes; the
status line; the index; the log; two worked examples.

## The layers
A binder is a folder in rooms/remember/, one per body of knowledge. sources/ holds
the documents as they arrived; they are read and never changed. A replaced document
is moved by a person into sources/superseded/. wiki/ holds the notes Claude writes.
index.md opens with what the binder holds and is the map of both. log.md says what
changed and when. A note is a map of a document, not a copy of it: it says what the
document is, where everything in it is, and what a person added; the document itself
is read whenever a claim from it is made.

## The document note
One per document in sources/, in a file named after the document: the source file's
name with its extension replaced by .md, so bylaws.pdf has bylaws.md; when two
sources differ only by their extension, the whole file name plus .md. The fixed
core comes first:
- Title
- Source: the file name in sources/
- Kind: what the document is, in a word or two
- Date stated: the date the document gives, or "no date stated"
- Status of the source: current, or superseded by <file>
- Written: YYYY-MM-DD, the day the note was written
- Summary: three to six lines of prose on what the document is, with no citations;
  the Contents lines say where each thing in it is
Then "Contents:", the document's own headings in its own order, one line each, with
the section number or the page and a few words on what is there, to the depth the
document's own table of contents goes, or its top two levels when it has none. The
note is as long as the document's headings make it; only a Contents that would pass
about a hundred lines goes one level less deep. Then "From us:", what a person
added that the document does not say, each line cited to the person and the date,
like this: (your name, 2026-10-02). Then the Related lines, if any. A citation in a
document note names the heading as the document writes it, with the page where the
document has pages, like this: ("7.2 Signing authority", p. 12); the file is the
note's Source line. A topic note cites several documents, so its citations name the
file too: (bylaws.pdf, "7.2 Signing authority", p. 12).

## The topic note
One per kept answer, in a file named from its subject, lowercase with hyphens.
Title: the subject of the question. Then the answer, each claim with its citation
and the document's words quoted after it. Then "From us:", if the person added
anything, cited to them and the date. Then "Drawn from:" with the notes read. Then
"Sources:" with every document cited. Then "Written: YYYY-MM-DD". Then the status
line, last. Corrections are made in the note, and the log says so.

## Links between notes
A document touches a note when it makes a claim about the same specific thing the
note's document does, the same fund, clause, agreement, program or decision, so that
a reader of one needs the other for the full or current picture: it changes,
continues, confirms or contradicts a claim, or it is a version, renewal, amendment
or report on the other. Same binder, same organization or same kind of document is
not touching. When a document touches a note, both notes get a line that names the
thing they share, in a few words:
Related: [title of the other note](its-file-name.md), the thing they share
A Related line that cannot name the thing is not written. A topic note's "Drawn
from:" lines and the index's Notes rows link the same way, without the reason. A
file name with spaces goes between angle brackets, or the link breaks:
[title](<Bylaws 2012.md>). A link always names a file that exists in wiki/.

## The status line
The last line of a topic note. "Status: not verified" until a person says they
opened the cited passage themselves and it holds; then "Status: verified by NAME,
YYYY-MM-DD". Saying yes to keeping a note is not saying it is verified.

## The index
Opens with one or two lines saying what this binder holds, naming the organization,
written when the binder is set up from the person's answer to one question, with
examples to pick from or change: "the documents that say how we are governed and
funded"; "everything about one program, from plan to report"; "what we have agreed
with each partner". Then two tables. One row per source: file, kind, date stated,
status. One row per note: the note's file, linked, which for a document note is its
document's name, then one line saying what it holds, then status. Never more than
one row per item. A run adds or changes its own rows and leaves every other line of
the file as it stands; the same holds for the log.

## The log
One line per operation, appended, never edited:
[YYYY-MM-DD] add | file
[YYYY-MM-DD] ask | subject | filed, verified by NAME; or filed, not verified; or
not filed; or silent
[YYYY-MM-DD] correction | note | what changed

## Two worked examples
Examples of the shape only; the documents and the facts in them are made up.
A governance note, after the core. Contents: 1 Name and purpose, p. 1; 2 Members,
who may join and how membership ends, p. 2; 3 Meetings of members, the AGM, notice
of 30 days, quorum, pp. 3-5; 4 The board, number of directors, two-year terms ending
at the AGM, p. 6; 5 Officers, p. 8; 6 Conflict of interest, p. 10; 7 Contracts and
signing, two signing officers, p. 12; 8 Finances and audit, p. 13; 9 Amendments,
p. 15. From us: never formally replaced, but fourteen years old; the organization
has since been renamed (our director, 2026-10-02). Related: [Signing
authority](signing-authority.md), who may sign contracts.
A program note, after the core. Contents: Purpose, p. 1; Schedule, the fall session
October to December, p. 2; Who it is for, p. 3; Budget, 12 places, 2 facilitators,
p. 4; Evaluation, how it will be judged, p. 5. From us: none yet.
