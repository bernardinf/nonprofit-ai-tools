# Workspace setup

Instructions for Claude, run once in a new AI-base. Do Parts A to D, in order. Check each item before going on to the next, and stop and tell me if a check fails.

## Part A. The workspace

Bring this workspace to this end state.

1. These empty folders, and no others: rooms/repurpose/input, rooms/repurpose/sources, rooms/repurpose/versions, references, .claude/skills.

2. The file CLAUDE.md with exactly this content, after asking me for my organization's name and what it does in one line, which go in the first section:

```
# House rules for AI-base

## Who we are
[Organization name]: [what it does, in one line].

## Conventions
- Dates are written YYYY-MM-DD.

## The map
- rooms/: one folder per kind of work. rooms/repurpose/: the documents we make
versions of in input/; documents we already wrote for each audience in sources/,
one folder per audience; versions and their integrity reports in versions/, one
folder per document. The rules are in the /repurpose and /audience skills.
- references/: knowledge shared by skills: our audiences and how we write for
each; our rules for what may enter AI-base, in privacy-floor.md; the map of this
workspace, file-map.md, made by /map-workspace.
```

3. The file references/privacy-floor.md with exactly this content, today's date in the first line:

```
# What may enter AI-base

Written from the course's proposal on YYYY-MM-DD and edited to match our policy.
- Before any identifiable information about an individual learner, client,
participant, donor, or member enters AI-base, a conservative assessment is made:
is it needed, does our policy allow it, and is scrubbing enough for this use.
- Scrubbing removes information but is not anonymization. Whether a scrubbed
document is safe enough is judged case by case, by a person.
- No background-check or sensitive HR documents.
- When in doubt, leave it out and ask.
```

4. The file references/audiences.md with exactly this content:

```
# Our audiences

An audience is one of the groups we write for. Its block says how we write for
them. Every skill that writes for one of our audiences reads this file.

## plain
Who reads it: the general public, including people who read at about grade 8 or
below; nothing about our subject is assumed; they read to find out what applies
to them and what to do.
Written from: the British Columbia plain language checklist, version 3.0, 2023.
How it comes across: clear, not childish; friendly, not chummy; direct, not
bossy; plain, not bare.
The settings:
- Formality: conversational; everyday words; contractions allowed.
- Stance: objective; "we" for us and "you" for the reader; no feelings or
judgments added; claims said flat; other voices only as the source has them.
- Authority: in the reader's service; tells them plainly what to do.
- Warmth: warm, measured.
- Reading level: grade 8 or below; sentences of 15 to 20 words at most; one idea
per sentence; active voice, present tense; a complex term defined where it first
appears, or replaced; an acronym spelled out first.
- Presentation: the source's; shorter where the source repeats itself; a
paragraph holds one topic in 5 sentences at most.
Never sounds: official; dense; patronizing.
```

5. The skills from starter.zip unzipped into .claude/skills, so that .claude/skills/repurpose/SKILL.md, .claude/skills/audience/SKILL.md and .claude/skills/map-workspace/SKILL.md exist, then starter.zip deleted.

## Part B. The redaction tool

Install the redaction tool from redaction-tool.zip, in my home folder, outside this workspace. Do exactly these steps, in order.

1. Make a folder named redaction in my home folder.
2. Build a Python virtual environment named .venv inside it, with Python 3.14.
Check that the environment's own python exists before going on.
3. With the environment's python, pip install these six packages and no others:
gliner2 torch transformers peft accelerate pypdf. This is about a gigabyte. If
the download stalls at zero bytes for several minutes, stop it, set the
environment variable HF_HUB_DISABLE_XET to 1 for that command, and run it again.
4. Unzip redaction-tool.zip and copy its .py files and practice-note.txt into
the redaction folder. The note is invented, there to try the tool on. Copy it
without changing it.
5. Run make_launcher.py with the environment's python. It should say "verified".
6. Run selftest.py with the environment's python. The first run downloads a
model of about a gigabyte and prints a page of warnings, which are expected.
It must end with "17 passed, 0 failed".
7. Run selftest.py a second time. Its last line should now say "network locked".
8. Delete redaction-tool.zip and the unzipped folder from this workspace.
9. On Windows, pin the redaction folder to Quick access with this command:
powershell -NoProfile -Command "(New-Object -ComObject Shell.Application).Namespace((Join-Path $env:USERPROFILE 'redaction')).Self.InvokeVerb('pintohome')"
On a Mac, do not try: tell me in the report to drag the redaction folder into
the Finder sidebar myself.

## Part C. Gemma 4, the offline assistant

Gemma 4 is a language model that runs on this computer, inside an app named Unsloth Desktop. Install the app where you can, and download the model.

1. The app. On Windows, install it for this account only, with this command: winget install --id UnslothAI.Unsloth -e --source winget --accept-package-agreements --accept-source-agreements. If winget is missing or the install fails, download https://github.com/unslothai/unsloth/releases/latest/download/Unsloth-Desktop-Windows.exe into my Downloads folder, do not run it, tell me in the report to open it and follow its steps, and go on. If that download fails too, do not look for another route: tell me to download the app from https://unsloth.ai/ and install it by hand, and go on. On a Mac, install nothing: download https://github.com/unslothai/unsloth/releases/latest/download/Unsloth-Desktop-MacOS.dmg into my Downloads folder, do not open it, tell me in the report to open it and drag Unsloth into Applications, and go on. If the download fails, tell me to download the app from https://unsloth.ai/ and install it by hand, and go on.

2. The folder. Make sure a folder named Local Models exists in my home folder, outside this workspace.

3. The memory. Find how much memory (RAM) this computer has, in GB, and tell me.

4. The lighter model, for every computer, about 4 GB. Download this file into Local Models, keeping its name, with a tool that can resume an interrupted download (curl -L -C - is one). Run it in the background and look at it every few minutes; it is long.

https://huggingface.co/unsloth/gemma-4-E4B-it-qat-GGUF/resolve/main/gemma-4-E4B-it-qat-UD-Q4_K_XL.gguf

5. The heavier model, about 7 GB, only if this computer has 12 GB of memory or more. The same way:

https://huggingface.co/unsloth/gemma-4-12b-it-GGUF/resolve/main/gemma-4-12b-it-UD-Q4_K_XL.gguf

6. Check that each file you downloaded is larger than 3 GB. A smaller file is a failed download: delete it and download it again.

## Part D. Report

1. List every file and folder under AI-base, and say what each is for in a line.
2. Give me the last line of the second self-test, and say where the redaction launcher and the practice note are.
3. Say whether Unsloth Desktop is installed or left to me, and which model files are in Local Models, with their sizes.
4. When everything above passed, delete this file, workspace-setup.md.
