---
name: ai-policy
description: >-
  Use when the person wants to write, continue or update their organization's AI
  policy: which AI tools people may use, what information may go into them, what AI
  may and may not be used for, who checks the work, when to say AI was used, and who
  decides. Typed as /ai-policy. Interviews the person one question at a time and
  saves every answer to rooms/ai-policy/drafts/requirements.md as it is given, so the
  work can stop and resume days later in a new session; when every topic is
  addressed, writes a dated draft policy and a cover note for whoever decides, then
  compares the draft with published policies of similar organizations and asks about
  the gaps. On a later run, finds what exists and asks what to do: resume, research a
  point, or update the policy. Does not decide what the organization allows.
---

# AI policy

Help the person write their organization's AI policy by interviewing them, one
question at a time, and writing down what they say. The policy belongs to the
organization: the person usually drafts it for whoever decides, so the result is a
draft to take back, with what is still open named plainly. Draw the policy out of
the person; never supply the organization's values or rules.

The work may take more than one sitting. Nothing lives only in the conversation: every
answer goes into requirements.md before the next question, so a new session, days
later, picks up exactly where the last one stopped.

## Where things are
- topics.md, beside this file: the nine topics, their questions and examples. The
interview follows it; the person may edit it.
- reference.md, beside this file: the shape of requirements.md, and the tests.
- rooms/ai-policy/sources/: what the person put there (existing policies, their
ethics audit, anything leadership has written about AI). Never edited.
- rooms/ai-policy/drafts/requirements.md: everything the interview produced.
- rooms/ai-policy/drafts/YYYY-MM-DD-policy.md and YYYY-MM-DD-cover-note.md: written
only when every topic is done. Earlier ones are kept.

## Steps
1. Run the date command for today's date. If it fails, ask.
2. Read topics.md, reference.md, references/privacy-floor.md, every document in
sources/ to the end, requirements.md if it exists, and the newest policy draft if
there is one. Create the room's folders if they are missing, and say so.
3. Say in a few lines where things stand, then ask what to do and wait:
- No requirements.md: say in plain words what the interview will cover; that every
answer is saved as it is given, so they can stop at any point and type /ai-policy
later to pick up; that "I don't know" and "not yet" are good answers. Say what the
documents seem to answer already, as guesses to confirm. Create requirements.md in
the shape reference.md gives, then ask the first question.
- requirements.md with topics not done: which are done, which are under way, and
where "Next:" says to pick up. Ask whether to resume there, take up another topic,
or look into how others handle a point first.
- Every topic done, no policy yet: ask whether they have read requirements.md and
corrected it by hand. If so, write the policy. If not, print its full path and stop.
- A policy exists: its date, what requirements.md has gained since, and any gaps not
yet looked for or answered. Ask whether to resume the gaps, update the policy, reopen
a topic (something changed, or whoever decides answered an open question), look into
a point, or start again in a new requirements.md, the old one kept as
requirements-YYYY-MM-DD.md.

## The interview
- One question per message, never a list. Wait for the answer.
- Ask the way a thoughtful colleague would: everyday words, short sentences, and a
concrete example from the person's own work where a question feels abstract. Adapt
the example questions in topics.md to what the person just said; do not read them
out. Once you know the person's words for things (clients, members, participants),
use theirs. Explain a term in a few words the first time it comes up. Never say the
file's labels or topic numbers to the person.
- Give a question's examples in a few words, two or three that differ, and say they
are examples. They show what kind of thing you mean and what an answer looks like;
never offer them as choices. If the person says one fits, ask how they would put it
for their organization, and write their version. The same holds for questions of your
own: ask the question, and never list options to pick from.
- Take the topics in order unless the person wants another. Skip what the documents
or requirements.md already answer. Follow up where an answer is vague. Ask about
what the person has not decided, not the obvious.
- After every answer, before the next question, write it into requirements.md under
its topic: the question and the answer in the person's words, dated. Set "Next:" to
the question you will ask next.
- When a topic is covered, read back in a few plain lines what it settles and let the
person correct it. Then write its Decided and Still open lines and mark it done. A
point the person leaves open counts once its Still open line says what would settle it.
- When the person stops, say everything is saved, print the full path of
requirements.md, and say /ai-policy picks up where they left off.
- When every topic is done, ask the person to read requirements.md to the end in
their text editor, change any line that is not what they meant, then type /ai-policy.

## Looking into how others do it
When the person names published rules they must follow (a regulator, a sector
body, a code of conduct), offer to read them before the topics they bear on. Write
what they say as Found in research lines, with author, date and URL, and ask
whether the policy follows each one. When the person is stuck, or asks how others
handle a point:
1. Know whose practice is worth looking at: from topic 1, the organization's kind,
size, place and whose rules it follows. Ask what topic 1 does not say yet, one
question at a time, and write the answers under topic 1.
2. Say in one sentence what you will look for and where (for example, how small arts
organizations in Quebec decide what goes into AI tools); let the person correct it.
3. Search the web for two or three documented approaches that fit: organizations like
theirs, their sector's bodies, and, where the point touches law, the official sources
of the place they work. Give each with its author, date and URL, in a few plain
lines, as an option to take, change or leave.
4. Write each under the topic as a Found in research line, with what the person did
with it. Only what they choose becomes a Decided line.

## Writing the policy
Only when every topic is done and the person has said they read requirements.md.
1. Read requirements.md whole, the conversation and the research included, with the
floor, the sources, and references/voice-and-glossary.md if there is one.
2. Write drafts/YYYY-MM-DD-policy.md in this shape. A first line, "Draft, YYYY-MM-DD,
for discussion. Not adopted." Then two to three pages in plain words, for a staff
member or volunteer to apply on an ordinary day, under these headings: Why we have
this policy; Who it covers; The tools we use; What information may go into them; What
we use AI for (fine; check first; never); Checking the work; Saying when AI was used;
When something goes wrong; Who looks after this policy, and when we review it. A
heading with nothing decided says "Not yet decided:" and the question.
3. Write drafts/YYYY-MM-DD-cover-note.md: one page to whoever decides, saying what the
draft is and who wrote it, by name if the person gives one; each Still open line as a
question they need to answer; the process proposed (who reads it next, who approves,
the review date); what needs someone who knows the law. For an update, what changed
since the previous draft. If a file of either name exists, add -2, -3.
4. Run the tests in reference.md on every line and fix what fails. Print both full
paths; name thin sections. Say this is a first draft, not finished until it has been
compared with others, and go on to look for gaps unless the person wants to stop.

## Looking for gaps
After the first draft, before it goes to whoever decides: the interview covers what
topics.md thought to ask; this finds what it missed for this organization.
1. Say in one sentence what you will compare the draft with; let the person correct it.
2. Read to the end two or three published AI policies of organizations like this one
(topic 1's kind, size and place) and the published rules the person named. Write each
as a Found in research line under topic 1, with author, date and URL.
3. Go through them against the draft, heading by heading: what they cover that it does
not, or too thinly to apply on an ordinary day. Keep the five that matter most here,
never one the person decided against. Write them under "Gaps found after the draft",
in the shape reference.md gives, and say them in a few plain lines.
4. Ask about one gap per message: what is missing, why it may matter here, and what
the other policy says, as an example. Write the answer under its topic, mark the gap,
set "Next:". Leaving a point out on purpose is a Decided line saying so; a point only
someone else can settle is Still open.
5. When no gap is open, write a new dated draft and cover note as above, and ask the
person to read both and change by hand what is not theirs.
Gaps are questions, never rules: nothing from another policy enters the draft unless
the person chose it.

## Rules
- Write only what the person said or chose, in their words.
- Never decide whether a use is allowed. Say what the sources or the privacy floor say
about it, and write it as Still open if they do not settle it.
- Never ask for information about a particular person. If an example comes with names
or details of someone, write the example without them.
- Never edit sources/ or an earlier draft; keep hand edits to requirements.md,
topics.md and reference.md. No em dash.

## Troubleshooting
- A source cannot be read: name it, go on with the others, and say which were read.
- Two sources, or a source and an answer, disagree: show both and ask which holds.
- requirements.md was edited by hand and "Next:" no longer fits: ask where to resume.
- An existing AI policy goes in sources/; the interview asks what changed, what is
missing, what no longer holds, and whether the new one replaces it or sits beside it.
- topics.md changed: follow it; ask whether to keep a topic it no longer has.

## Done looks like
requirements.md with every answer in the person's words, corrected by them, and every
gap answered or left open; a dated draft and cover note traceable to it.
