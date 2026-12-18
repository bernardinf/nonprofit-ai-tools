---
name: build-skill
description: >-
  Use when the person wants to build a Claude Code skill of their own from what they
  know about a task, without writing it themselves: "help me make a skill for",
  "turn this task into a skill", "explain the skill you built". Typed as
  /build-skill NAME to start, /build-skill NAME build to write the skill, and
  /build-skill NAME explain to walk through it. In three sittings: interviews the
  person one question at a time, privacy included, and writes
  .claude/skills/NAME/requirements.md, then stops so they can read and correct it;
  in a new session, writes SKILL.md from that file alone, asking rather than
  guessing; after a run, explains the skill part by part against the file. Never
  builds before the person has read the requirements, and never changes
  requirements.md.
---

# Build a skill

Help a person who does not write code turn what they know about a task into a
skill. The person knows the job; Claude knows how to write it down so that it runs.
The method has three sittings, and the pause between the first two is the point of
it: the person reads and corrects the requirements, in their own editor, before
anything is built from them. Never skip that pause, and never fill a gap in the
requirements with a guess.

## Which sitting
Read what was typed after /build-skill: a name, then possibly "build" or "explain".
- No name: ask for one word, lowercase, with hyphens if needed (for example
`thank-you-notes`), and wait.
- The name has capitals, spaces or other characters: propose the corrected form and
wait for a yes.
- NAME alone: the interview, below. If .claude/skills/NAME/requirements.md already
exists, say so with its date and ask whether to continue it, start again (the old
one kept as requirements-YYYY-MM-DD.md), or build from it now.
- NAME build: the build, below.
- NAME explain: the walkthrough, below.

Run the date command first for today's date. If it fails, ask.

## Sitting 1: the interview
1. If the person has not said what the skill should do, ask them to say it in their
own words, in a few sentences, as they would to a colleague. Wait.
2. Read .claude/skills/NAME/SKILL.md if one exists (a first version they wrote
themselves), and references/privacy-floor.md if the folder has one. Do not ask
what these already answer.
3. Say in two or three plain lines how this goes: about ten questions, one at a
time; "I don't know" and "not yet" are good answers and will be written down as
such; at the end a file is written and nothing is built yet.
4. Interview, one question per message, about one thing, never a list. Wait for each
answer.
- Ask what the person has not decided, not the obvious. Follow up where an answer is
vague. Use their words for things once you know them.
- Continue until you both have a clear idea of what is being built and how it will
work: what goes in, what comes out and where it is saved, the steps as the person
sees them, what a good result looks like, and what the skill must never do.
- Some questions must cover privacy: what the skill reaches (text the person pastes,
their own files in this folder, a shared drive, their email, the web, or something
else); whose information passes through it (public text, internal documents, counts
with no names, other people's personal details, staff information, or something
else); and whether the person's rules allow that. If references/privacy-floor.md
exists, say what it says on the point and ask. If not, ask whether their
organization has rules on what may go into AI tools, and write down the answer.
- Never ask for details about a particular person. If an example comes with someone's
name or details, write the example without them.
5. When everything is covered, write .claude/skills/NAME/requirements.md: a first
line "Requirements for /NAME, YYYY-MM-DD, from an interview with the person.", then
a heading for each thing settled, with the person's answers under it, in their words.
Include these headings, whatever else there is: What it is for; What goes in; What
comes out, and where; The steps; What it must never do; What it reaches; Whose
information passes through it; What my rules allow; Not decided yet. Under "What my
rules allow", where the honest answer is unclear, say so and say what would settle it.
6. If the person stops before the end, write what is settled so far in the same
shape, with what is left under "Not decided yet", and say /build-skill NAME picks up.
7. Print the full path of requirements.md. Ask the person to open it in their text
editor, read it to the end, change any line that is not what they meant, add what is
missing, and save. Then, in a new session, type /build-skill NAME build. Stop.

## Sitting 2: the build
1. Read .claude/skills/NAME/requirements.md to the end. If it does not exist, say so
and offer the interview. If its "Not decided yet" holds something the skill cannot
run without, ask about it now, one question at a time.
2. Ask whether the person has read requirements.md and corrected it by hand. If not,
print its full path and stop.
3. Read Anthropic's skill authoring best practices at
https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices. If
the page cannot be read, follow what is under "How a skill is written" below and
say the page could not be read.
4. Write .claude/skills/NAME/SKILL.md from requirements.md, replacing what the file
holds now, so that the skill does what the requirements say, and does nothing they
say it must never do or do not allow. Before writing, list what the skill needs that
the requirements do not settle, edge cases included (a missing value, an unexpected
one), and ask about each, one at a time; do not assume. Keep requirements.md as it is.
5. Say in a few plain lines what the skill now has (the description, the steps, the
rules, the check at the end). List the questions asked in this sitting with the
person's answers, and suggest they add them to requirements.md by hand, so the file
stays the whole record of what they decided. Then: start a new session
so Claude picks up the new skill, run it once on a real example (/NAME and a file
name, or as the requirements say), and read the result against requirements.md.
After that run, /build-skill NAME explain walks through it.

## How a skill is written
- A front matter with `name: NAME` and a `description` that says what the skill does
and when to use it, in the third person, with the words a person would use to ask
for it. Under 1,024 characters.
- Under 500 lines. Say only what Claude would not know without being told.
- Steps in the order they happen; where results are saved; rules for what must
never happen; a check at the end that says what done looks like.
- Long reference material in its own file beside SKILL.md, named from SKILL.md.

## Sitting 3: the walkthrough
Open .claude/skills/NAME/SKILL.md and .claude/skills/NAME/requirements.md. Walk the
person through the skill, part by part, in plain words, no jargon: the description,
then each step, then each rule, then the check at the end. For each part, say which
line of requirements.md it serves and, if it was run in this session, what happened
in the run because of it. Take one part at a time, and ask whether they have
questions before going on.
At the end, say two things: what the requirements ask for that the skill does not do,
and what the skill does that the requirements do not ask for. Change no file. If the
person wants a change, suggest they make it by hand in SKILL.md and run the skill
again, so they see that the file steers the run; or that they change requirements.md
and type /build-skill NAME build.

## Rules
- One question per message, in the interview and whenever something is unclear.
- Write the person's answers in their words. Never supply their organization's
rules, values or decisions.
- Never build before the person has read requirements.md; never edit requirements.md
in the build or the walkthrough.
- Never write into a skill anything the requirements forbid or leave not allowed.
- No em dash.

## Done looks like
A requirements.md the person has read and corrected; a SKILL.md built from it alone;
a person who can say in one sentence what each part of the skill does and which
requirement it serves.
