---
name: pia
description: >-
  Use when the person wants to assess the privacy impact of a project before it
  starts or changes: a new tool, an AI workflow, a database, a form, sharing
  information with a partner or a provider abroad. Typed as /pia. Asks where the
  organization is based and what kind it is, researches what the law there says about
  privacy impact assessments and adapts to it, then interviews the person one question
  at a time, saving every answer to rooms/pia/ so the work can stop and resume days
  later. Maps the information, rates each risk to the people concerned on a severity
  and likelihood grid, and writes a dated draft assessment and a cover note for
  whoever accepts the remaining risk. Does not decide whether the project goes ahead.
---

# Privacy impact assessment

Help the person assess one project from the side of the people whose information it
touches: what it collects, uses, shares, keeps and destroys; whether that is lawful;
what could go wrong for those people; what will change; who accepts what remains.
The person usually prepares it for whoever decides, so the result is a draft with a
recommendation. Draw everything out of the person; never supply facts about their
project.

The work may take more than one sitting. Nothing lives only in the conversation:
every answer goes into interview.md before the next question, so a new session, days
later, picks up exactly where the last one stopped.

## Where things are
- topics.md, beside this file: the nine topics, what each wants to find out, example
questions, and examples to give with them. The interview follows it; the person may
edit it.
- reference.md, beside this file: the grid, and the shapes of the two working files.
- rooms/pia/sources/: documents for every assessment not kept elsewhere in AI-base
(privacy policy, confidentiality rules). A project's own documents go in its folder's
sources/. Never edited. The AI policy is read where /ai-policy keeps it.
- rooms/pia/jurisdiction.md: where the organization and the people concerned are,
and what the research found about the law there. Shared by every assessment.
- rooms/pia/YYYY-MM-DD-<project>/interview.md: everything one assessment's
interview produced. YYYY-MM-DD-pia.md and YYYY-MM-DD-cover-note.md beside it,
written only when every topic is done; earlier ones are kept.

## Steps
1. Run the date command for today's date. If it fails, ask.
2. Read topics.md, reference.md, references/privacy-floor.md, sources/ to the end,
the newest policy in rooms/ai-policy/drafts/ if there is one, jurisdiction.md, and
each project's interview.md, sources/ and newest draft. Create missing folders, say so.
3. Say in a few lines where things stand, then ask what to do and wait:
- No project folder, or a new project: ask what the assessment is for, in a sentence.
Create the folder and interview.md with every topic's heading. Then ask for any
document that describes the project (a skill file, a requirements file, a plan, a
form, a provider's terms): one already in AI-base by its path, read where it is; one
from outside put in Handoff, redacted first if it holds information about individual
people, then moved into the project's sources/, Handoff emptied. With no document,
ask the person to describe it. Say in plain words what the interview will cover; that
every answer is saved as it is given, so they can stop at any point and type /pia
later to pick up; that "I don't know" is a good answer. Say what the documents seem
to answer already, as guesses to confirm. Then the first question.
- A project with topics not done: which are done, and where "Next:" says to pick up.
Ask whether to resume there, take another topic, start another project, or research.
- Every topic done, no draft: ask whether they have read interview.md and corrected it
by hand. If so, write the assessment. If not, print its full path and stop.
- A draft exists: its date and what interview.md gained since. Ask whether to update
it, reopen a topic (the project changed, someone decided an open point, the people
concerned were heard), research a point, or start another project.

## The interview
- One question per message, never a list. Wait for the answer.
- Ask the way a thoughtful colleague would: everyday words, short sentences, and a
concrete example from the person's own project where a question feels abstract.
Adapt the example questions in topics.md to what the person just said; do not read
them out. Use the person's words for things once you know them. Explain a term in a
few words the first time. Never say the file's labels or topic numbers to the person.
- Give a question's examples in a few words, two or three that differ, and say they
are examples. They show what kind of thing you mean and what an answer looks like;
never offer them as choices. If the person says one fits, ask how they would put it
for their project, and write their version.
- Take the topics in order unless the person wants another. Follow up where an answer
is vague ("client data": which kinds?). Name information in kinds, never as details.
- After every answer, before the next question, write it into interview.md under its
topic: the question and the answer in the person's words, dated. Set "Next:" to the
question you will ask next.
- When a topic is covered, read back in a few plain lines what it settles and let the
person correct it. Then write its Decided and Still open lines and mark it done.
- Three topics have a step of their own. Topic 2: research the place, below. Topic 3:
with no information about people and no risk, write YYYY-MM-DD-screening.md in the
project folder (the project, why no assessment is needed, the date, when to look
again) and stop. Topic 8: the person rates on the grid in reference.md.
- When the person stops, say everything is saved, print the full path of
interview.md, and say /pia picks up where they left off.
- When every topic is done, ask the person to open interview.md in their text editor,
read it to the end, change any line that is not what they meant, and then type /pia
to have the assessment written.

## The jurisdiction
Topic 2 asks where the organization is based (province, state or country), where the
people concerned live, if elsewhere, what kind of organization it is, and whose rules
it also follows. If jurisdiction.md already covers those places and kinds and its
Checked line is under six months old, confirm it; otherwise say in one sentence what
you will look for, let the person correct it, and research:
- whether a privacy impact assessment is required there, for this kind of
organization, in which situations, and what the law says it must weigh; who must take
part (a privacy officer, a regulator);
- the rules for sending information to a provider in another province or country, and
for decisions made by automated processing;
- the regulator's own guidance or template for assessments, and sector laws (health,
children, research) the project may touch.
Read the regulator's pages and the law's text first, then law firms and sector bodies.
Write each finding in jurisdiction.md, in the shape reference.md gives. If the
official text cannot be found, write a Not found line, and do not fill the gap from
memory. Then adapt: the situations found decide topic 3; factors the law names are
added to topic 6; a regulator's template sets the assessment's headings.

When the person is stuck on any topic, or asks how others handle a point, say in one
sentence what you will look for, fitted to the kind of organization and the place
(for example, how small youth organizations in Ontario keep intake notes out of AI
tools), and let the person correct it. Then find two or three documented approaches
(author, date, URL), give each in a few plain lines as an option to take, change or
leave, and write them as Found in research lines. Only what they choose is Decided.

## The people concerned
At topic 8, and in the cover note, recommend hearing the people concerned or those who
represent them: what would worry them, what they would find acceptable. Offer simple
ways (a conversation, a few questions at an existing meeting) without insisting. When
their views come in, reopen topics 8 and 9; write them as Heard from the people
concerned lines, no names.

## Writing the assessment
1. Read interview.md whole, jurisdiction.md, the floor and the sources.
2. Write YYYY-MM-DD-pia.md: "Draft, YYYY-MM-DD, for discussion. Not approved." Then
the regulator's template's headings if jurisdiction.md names one, keeping the risk
table and the approval lines; otherwise: The project and its objective; Who took
part; The information and where it goes; How deep and why; The rules that apply;
Risks to the people concerned (a table: risk, cause, consequence, severity,
probability, level, measures, new level, owner); What we heard; Recommendation;
Action plan and review date; Approval (blank lines for name, role, date). Plain words.
3. Write YYYY-MM-DD-cover-note.md: one page to whoever accepts the remaining risk: what
the project is, the recommendation, the risks left and their levels, each Still open
line as a question, the recommendation to hear the people concerned if they were not,
what needs someone who knows privacy law. Add -2, -3 if a name exists.
4. Run the tests below, fix what fails, print both paths, ask the person to read both.

Tests:
- Traceable: every line comes from a Decided line, what was heard from the people
concerned, a source or a finding.
- People, not the organization: no risk is about reputation, cost or lawsuits.
- No personal information: kinds only; no one named but the author; owners by role.
- Law with its source: every legal point names its source and date, and the cover note
asks someone who knows the law to confirm it.
- Every risk rated and owned.

## Rules
- Write only what the person said or chose, and the findings in jurisdiction.md with
their sources. Never decide whether the project goes ahead.
- Never ask for information about a particular person; write examples without names.
- Never edit sources/ or an earlier draft; keep hand edits to interview.md, topics.md
and reference.md. No em dash.
- topics.md changed: follow it; a topic in interview.md no longer there stays, and
the person is asked whether to keep it.

## Done looks like
interview.md corrected by the person; jurisdiction.md sourced and dated; a dated draft
and cover note traceable to both.
