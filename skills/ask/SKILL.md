---
name: ask
description: >-
  Use when the person asks a question the organization's documents in a binder of
  the remember room should answer: "what do our bylaws say about", "when is the
  report due to", "who can sign", "what did we agree with". Typed as
  /ask BINDER QUESTION, or /ask QUESTION when there is one binder. Finds the answer
  through the binder's notes, reads it in the document, quotes and cites it, says
  when the binder is silent, and offers to keep the answer as a note. Does not take
  in documents (use /add) and never changes anything in sources/.
---

# Ask

Answer one question. The notes say where to look; the document says what is there.
Every claim is read in the document, quoted and cited, or the binder is silent. Then
offer to keep the answer as a note, written only after the person has read it.

## Steps
1. Read references/remember-binder.md whole.
2. Name the binder. If the first word after the command is a binder's name in
rooms/remember/, that is the binder and the rest is the question. If there is one
binder, use it and take everything typed as the question. If there are several and
none is named, list them and stop. Nothing typed after the binder: ask for the
question.
3. Read the binder's index.md whole; its opening lines say what the binder holds.
4. Read, whole, every note whose index line bears on the question. Do not read a
part of a note. A note's Contents lines say where in its document each thing is.
5. Before a claim from a note is said, open the document the note cites, at the
heading as written or the page the citation gives, and read the passage; the note
says where to look, the document says what is there. If the passage says what the
note says, the claim is said with the passage's words quoted. If it does not, search
the document; answer from what the document says, say that the note was wrong, and
offer the correction as in step 9. When no note bears on the question, open the
documents whose index lines or Contents lines could hold it, and any document in
sources/ that has no note yet, before the binder is called silent. A From us line
is cited to the person and is not looked for in a document.
6. Answer in the chat. Every claim carries a citation, the document file and the
heading as written, with the page where there are pages, and under it the
document's own sentence in quotation marks, as read in step 5; or, for a "From us"
line, the person and the date as the note gives them; where a From us line and a
document differ, give both and say which is which. Where the notes and the
documents do not answer, say "The binder is silent on this" and name what document
would answer it; do not answer from general knowledge. Where two notes disagree,
quote both lines and say so.
7. Where the binder was silent, append one log line, [YYYY-MM-DD] ask | subject |
silent, and stop; a silence is not kept as a note. Otherwise ask: "Keep this as a
note?" On no, append one log line, [YYYY-MM-DD] ask | subject | not filed, and
stop. On yes, run the date command (ask if it fails) and show the topic note in the
shape the shared file gives: a title that is the question's subject, the answer with
its citations, "From us:" for what the person knows that the documents do not say,
each line cited to them and the date, "From us: none" until they add something,
"Drawn from:" with the notes read, "Sources:" with every document cited, "Written:"
with today's date, and the status line "Status: not verified". Then ask one
question, in these words: "Have you opened the cited passage yourself? Type your
name to mark the note verified, or 'not yet'." Stop and wait.
8. Anything typed that is a sentence rather than a name or "not yet" is a change to
the note, not an answer to the question, as in /add: if it says the answer misread a
document, reread the passage and change the line; if it adds what the person knows
and the documents do not say, it goes under "From us", cited to their name and
today's date, the name asked for if the chat has not given it. Show the note again
whole, ask the question again, and wait. On a name: write the note with "Status:
verified by NAME, YYYY-MM-DD". On "not yet": write it with "Status: not verified".
Either way, if a topic note of that subject exists, propose the change to it instead
of a second note and wait again. Then add one index line and append one log line:
[YYYY-MM-DD] ask | subject | filed, verified by NAME, or filed, not verified.
9. Later, when the person says they opened the cited passage and it holds, change
the status line to "Status: verified by NAME, YYYY-MM-DD" with the name they give,
and append a log line saying so. If they say it does not hold, or quote the document
against a line, fix the note as they say, keep or set "not verified", and append a
log line, [YYYY-MM-DD] correction | note | what changed. If they add something the
documents do not say, add the line under "From us", cited to them and that day's
date, leave the status line as it stands, and append the same kind of log line.

## Rules
- Never edit, rename, move or delete anything in sources/. Write only in wiki/,
index.md and log.md of the named binder.
- A claim without a citation is not written: a document and its heading, with the
passage quoted after it was read in this run, or the person and the date under
"From us". A note is where to look, never what to say. A question the binder cannot
answer gets "The binder is silent on this", never a guess.
- Write nothing before the person has said yes to the note shown.
- A note's status is "not verified" until the person says they opened the cited
passage themselves; the skill never sets "verified" on its own, and a yes to filing
is not a yes to verified.
- Index lines are one line each. The index and the log are changed one line at a
time: add or change the line the step names and leave every other line as it
stands; never rewrite or reformat the file.

## Troubleshooting
- The index is empty: say the binder has no notes yet and name /add.
- The question spans two binders: answer from the named binder and say which other
binder might hold the rest.
- A cited document cannot be opened, or is a scan with no text: say so, give the
claim as "from the note only, not read in the document", and do not file until it
is checked.
- The cited passage does not say what the note says: answer from the document,
quote it, say which line of the note is wrong, and offer the correction as in step
9; the note is fixed only on a yes.

## Done looks like
An answer in the chat with a citation and the document's quoted words on every
claim, or "The binder is silent on this" with one log line saying silent; if kept,
one note in wiki/ with Drawn from, Sources, Written and its status line, one index
line and one log line. Nothing in sources/ changed.
