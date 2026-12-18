# The three prompts behind /build-skill

Before /build-skill was a skill, it was three prompts that participants in the fall 2026 pilot course pasted into Claude Code, from the course guide. They are kept here word for word, so that anyone can use them without installing the skill, or with another assistant. Only one bracket was changed: it pointed to an exercise from an earlier week of the course.

Replace `[name]` with your skill's name, one lowercase word, everywhere it appears. The first prompt refers to `references/privacy-floor.md`, a file in which an organization writes what may go into AI tools; if you have none, say so when the question comes up.

## 1. The interview

In a new session, paste this, with your words in the brackets:

```
I'm building a new skill called [name]. Here is what I want it to do, in my
own words:
[what you want it to do, in a few sentences]
Interview me, one question at a time, to better understand what I have in mind.
Wait for each answer before the next question.
If my answers are vague, you can always ask me follow-up questions. We should
continue until we both have a clear idea of what we're building and how it's going
to be implemented. Some of your questions should cover the privacy profiles,
including what the skill reaches (text I paste, my own files in this folder,
a shared drive, my email, the web, or else), whose
information passes through it (public text, our internal documents, counts
with no names, other people's personal details, staff information, or else)
and whether my rules in references/privacy-floor.md allow that.
Do not ask the obvious; ask about what I have not decided. Where I answer
"I don't know" or "not yet", write that down as the answer.
When we have covered everything, write .claude/skills/[name]/requirements.md
with all our findings. Then stop.
```

Answer each question in a sentence or two, as you would to a colleague. "I don't know" and "we need to check" are good answers.

## 2. Read and correct the requirements by hand

Open `.claude/skills/[name]/requirements.md` in your text editor and read it to the end. Change any line that is not what you meant; add what is missing. Where it is unclear what your rules allow, the line should say so and say what would settle it. Save.

## 3. The build

In a new session, paste:

```
Read .claude/skills/[name]/requirements.md. From it, write
.claude/skills/[name]/SKILL.md, replacing what the file holds now, so that the
skill does what the requirements say, and does nothing they say it must never
do or do not allow. Follow Anthropic's
skill authoring best practices, found at
https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
If questions come up during the building process, ask me rather than making 
assumptions. Keep requirements.md as it is.
```

Then start a new session, so that Claude picks up the new skill, and run it once: `/[name]` and the name of a file to work on.

## 4. The walkthrough

In the same session as the run, paste:

```
Open .claude/skills/[name]/SKILL.md and .claude/skills/[name]/requirements.md.
Walk me through the skill, part by part, in plain words, no jargon: the
description, then each step, then each rule, then the check at the end. For
each part, say which line of requirements.md it serves and what happened in
the run just now because of it. I want to understand how the requirements were
actually implemented in the skill. Walk me through each section, one at a
time, asking me if I have follow up questions before proceeding.
At the end, tell me two things: what the requirements ask for that the
skill does not do, and what the skill does that the requirements do not ask
for. Do not change any file.
```
