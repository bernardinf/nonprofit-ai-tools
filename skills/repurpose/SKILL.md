---
name: repurpose
description: >-
  Use when the person wants a version of a finished document in rooms/repurpose/ for
  one of our audiences: the same kind of document, about as long, said for that
  audience, one of those in the audiences file. Typed as /repurpose AUDIENCE FILE, or
  several audiences then the file, for example /repurpose board volunteers
  handbook.pdf. Makes one version per audience with its integrity report,
  checked by a second reader. Does not change the original and does not add or
  edit audiences (use /audience).
---

# Repurpose

Create a version of the input document that says everything the input says and nothing else, the way the audience's
block describes; a second reader who did not write it checks that. Make one version
per audience named, each with its integrity report.

## Steps
1. Read what follows the command. Read audience names from the start until a word is
not one; the rest, spaces included, is the file: a file name, which is looked for in
rooms/repurpose/input/, or a path inside rooms/repurpose/ (input/ or sources/). If no
file of that name is there, or more than one, say so and stop. Nothing typed: list
the audiences in references/audiences.md and stop. Unknown audience: list the
audiences and stop. Audiences but no file: ask which document.
2. Read each named audience's block in references/audiences.md, the newest block
where there is a revised one.
3. Read the whole input file. If it cannot be read, name it, say so, and stop. If it
is too long for one version, ask the person to split it; never work from part of a
document.
4. Run the date command for today's date. If it fails, ask for the date.
5. For each audience in turn: write the version to
rooms/repurpose/versions/<document>/<audience>.md, where <document> is the file name
without its extension. First line: "Input: <file>. Audience: <audience>. Date:
YYYY-MM-DD." Then the version, following the audience's block and the Rules below. If
the file already exists, ask whether to overwrite it or to write <audience>-v2.md.
6. For each version, start a second reader: a subagent (the Agent tool) given the
full path of the input, the path of the version, the audience's block and the brief
below, and nothing from this conversation. With several audiences, start the readers
in parallel. Write what each returns, as it is, to
rooms/repurpose/versions/<document>/<audience>.integrity.md.
7. For each report: fix the version. Put back anything under Dropped, in the shortest
words that keep its meaning; rewrite anything under Meaning changed until it is the
same; remove anything under Not in the input. Leave Kept, not simplified as it is:
the person decides. Do not change the report's tables or counts: they describe the
version as the second reader read it. Add "## Revisions" at the end of the report,
one line per row you acted on: the row's number and heading, what the passage was,
what it is now; and one line per row under Needs a look that you left standing,
saying why. Then say in the chat, audience by audience, in this order: everything
under Needs a look, in the report's order, with what you did about each, or that it
is empty; the block's settings left unmet, if any; the counts; the paths of the
files.
8. If the person corrects a version afterwards, fix it and add the change to
Revisions.

## The second reader's brief
The version's first line is a label (input, audience, date), not text; do not report
it.
Compare the version with the input in two passes. First the items: every fact,
date, number, deadline, requirement, eligibility rule, caveat, contact detail,
program or partner name and quotation in the input. Then the ideas: every claim,
position, point of view, reason, judgment or recommendation the input states, and
what it leads with. An idea gets its own row even when its words are already an item
row; a sentence that states a figure and draws a conclusion from it gives two rows.
Then return one document with exactly the headings below, in this order, so that
what needs a person comes first. Every row under every heading is a table row with
the same six columns:

| # | Kind | Item, quoted | Where in the input | How the version has it | Status |

"#" counts through the whole file. Kind is one of: fact; date; number; deadline;
requirement; eligibility rule; caveat; contact detail; name; quotation; idea, with
whose view it is (the organization, a funder, a partner, participants, someone else).
The item is quoted from the input; under Not in the input, from the version. Status
for an item is one of: kept; reworded; kept, not simplified; dropped; not in the
input. For an idea: same; weaker; stronger; narrower; broader; reframed; dropped.
Under a heading with nothing to report, write "none."

# Integrity report: <file as the first line names it>, <audience> version, <date>
## Needs a look
### Not in the input: every fact, figure, name, claim, judgment, ranking, reason,
invitation or promise in the version that the input does not state; a heading, an
address to the reader, a question or a connective only when it says something the
input does not.
### Dropped: every item and every idea of the input the version does not carry.
### Meaning changed: every idea the version carries as weaker, stronger, narrower,
broader or reframed, and every item reworded so that its meaning is no longer the
same.
### Kept, not simplified: every term, acronym or figure the input uses without
defining it, the version carries as written, and the reader the block describes would
not know. The fifth column reads "as the input; not defined in the input." Whether
that is a problem is the person's call, not yours.
### Lead and order: only when the version leads with something other than what the
input leads with, or a passage has moved: one row for the lead, one for each passage
that moved. Otherwise write "none."
## Counts: one line for items (total; kept; reworded; kept, not simplified; dropped);
one for ideas (total; same; changed; dropped); one for not in the input; one for the
lead and the order.
## Reworded: every item carried in other words with the same meaning; the fifth
column gives the version's words.
## Kept: every item the version carries as the input has it, and every idea it
carries as the same, the fifth column "as the input."

Read the whole input. Do not judge the writing. Report only what survived, what
moved, and what was added.

## Rules
- Never edit, rename, or delete anything in input/ or sources/. Write only inside
rooms/repurpose/versions/<document>/.
- A version is the same kind of document as the input, said for that audience, and
about the length that kind of document has for that audience; a much shorter or
longer piece of writing is a different job, and if asked for one, say so and stop.
It keeps the content and the order of its input; its structure follows the block's
Presentation setting. It speaks in the same person as the input, "we" stays "we",
unless the block says otherwise.
- Nothing is added that is not in the input; where the input is silent, the version
is silent. The input decides what is said, the block how it is said. Headings that
name what a passage says, addressing the reader, a question the input answers, the
connectives between sentences: these are how, and the block governs them. A fact,
figure, name, claim, judgment, ranking, reason, invitation or promise the input does
not state never enters, however the block sounds. A setting that could only be met
with one (a gloss, a close on how to join) stays unmet; name it in the chat.
- These always survive: dates, deadlines, amounts, requirements, eligibility rules,
caveats and conditions, contact details, the names of programs and partners, and how
to take part. Program names, partner names and quotations from a person are carried
word for word. A caveat that cannot be simplified without changing its meaning is
kept as written, even if the version then runs longer, and said so in the chat.
- Never write the phrases that mark text as written by a machine or by the sector:
delve, it is worth noting, robust, unlock, leverage as a verb, in today's landscape,
empower, stakeholders, best practices, impactful. Say the plain thing instead. No em
dash unless the input uses one.
- Write for the reader as the block says: the version comes across as "How it comes
across" says, at the positions "The settings" give, and never as "Never sounds"
says. The input's content, said for this reader.

## Troubleshooting
- The input is already at the audience's level: say so; write the version and the
report anyway.
- The second reader cannot be started: say so and stop. Do not write the report
yourself.

## Done looks like
For each audience, two files in rooms/repurpose/versions/<document>/: <audience>.md
and <audience>.integrity.md, the report opening with what needs a look and ending
with a Revisions section. One message in the chat that opens with what needs a look.
The original untouched.
