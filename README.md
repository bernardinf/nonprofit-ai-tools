# The Mission-Driven Building Blueprint

Open tools, ways of working together and practical lessons that take the staff of small nonprofits from using AI to building with it. They build first for their own work. Then, with the people they serve, they build applications that improve those people's lives.

Most local nonprofits have no IT department. Their staff can now build with AI in plain language, but getting started is hard: the technical, the relational and the ethical sides of building are rarely tackled together. This repository gathers the pieces that let non-technical people start safely, and it will grow as the Blueprint does.

## Where it comes from

These are tools and automations I have built for nonprofits and other small organizations, in my work as a researcher, a teacher and a consultant.

The onboarding kit, the redaction tool and the skills come from a pilot course I ran in fall 2026 at the Centre for Human Flourishing, Concordia University (Montreal), funded by the Social Sciences and Humanities Research Council of Canada, with research ethics board clearance. Eight professionals from nonprofits in two provinces took part; five completed the course, and four now use tools they built in their daily work. These files are published as the participants received them.

The website answer bot, the giving-day workflow, the building rules and the research notes come from the automations I build for organizations through my consultancy, Sea Otter Works, adapted here for nonprofits.

## What is here

| Folder | What it is |
|-|-|
| [`onboarding-kit/`](onboarding-kit/) | Sets up a Windows or Mac computer so that AI works in a separate account, *AI-land*, which cannot read the person's own files. A shared *Handoff* folder is the only door between the two, and the person decides what goes through it. Two scripts, a guide for the person, and a setup file that Claude follows to install the rest. |
| [`tools/redaction/`](tools/redaction/) | Finds and masks names, phone numbers, addresses and other direct identifiers in Word, Excel, PowerPoint, PDF and text files, with a model that runs on the computer and locks the network once it is downloaded. Comes with a self-test and a practice note made of invented data. |
| [`skills/`](skills/) | Claude Code skills the participants used and adapted for their organizations: `/repurpose` and `/audience` rewrite one document for each of an organization's audiences, with an integrity report; `/add` and `/ask` keep a "binder" that maps the organization's own documents and answers questions with quotes and page numbers; `/ai-policy` writes the organization's AI policy by interview; `/pia` runs a privacy impact assessment by interview, adapted to the law where the organization is; `/map-workspace` draws a searchable map of a workspace. |
| [`references/`](references/) | Files the skills share: how a binder is kept. |
| [`templates/website-answer-bot/`](templates/website-answer-bot/) | An n8n chat bot for an organization's website, shown with a fictional community centre. It answers only from the organization's own pages and names its source; code blocks any price, date or link the pages do not back; a person is always reachable. English and French, with 28 tests that run on your own computer. |
| [`workflows/giving-day-texts/`](workflows/giving-day-texts/) | An n8n workflow that texts supporters on a giving day, built around consent: only people who said yes, at a decent hour, never twice, and STOP honoured at once. |
| [`docs/building-rules.md`](docs/building-rules.md) | The rules these tools follow: people stay in charge, rules come before AI, each tool sees only what its task needs, and tools stay small enough to maintain. |
| [`docs/research-notes/`](docs/research-notes/) | What research found before four automations were built: the options, what goes wrong, and the sources. |
| [`docs/privacy-gateway.md`](docs/privacy-gateway.md) | The design of the next piece: a gateway that lets an application use a low-cost cloud model without the model seeing who the people are. |

## How to use it

Start with the guide for your computer, [`onboarding-kit/Onboarding kit - Windows.md`](onboarding-kit/Onboarding%20kit%20-%20Windows.md) or [`onboarding-kit/Onboarding kit - Mac.md`](onboarding-kit/Onboarding%20kit%20-%20Mac.md). It explains why the setup comes first, then walks through it in three sittings. [`onboarding-kit/README.md`](onboarding-kit/README.md) says how to package the kit.

To use the website answer bot or the giving-day workflow, start from its README: each says what to connect and what to change.

To use a skill on its own, copy its folder into `.claude/skills/` in the folder where you work with Claude Code, then type its name, for example `/repurpose`.

Read a script before you run it. The setup scripts create an account and change who can open which folders; the top of each script lists every change it makes.

## Limits

These are working tools, not finished products.

- The redaction tool finds details that name someone, not details that identify someone without naming them ("the only wheelchair-accessible unit in the building"). A person still reads the result.
- The setup keeps the AI away from files on the computer. It does nothing for services connected to an AI account, such as a Google Drive.
- The skills were written for Claude Code. They are plain instructions and can be adapted to other assistants.
- The giving-day workflow has not been run against a real texting account, and it follows United States texting rules.

## What comes next

- The course, revised from the pilot: sixteen weeks in four stages, from using AI, to building skills a teammate can use, to linking skills into workflows, to sensitive work and the organization's AI policy.
- More templates to build and deploy applications, without an engineer.
- The privacy gateway, as code and as n8n and Make workflows.
- Lessons for building applications with the people an organization serves, and checks to run before an application is released.
- Guides on what low-cost and local models can and cannot do.

## Licence

The code (`.py`, `.js`, `.mjs`, `.ps1`, `.sh`, `.cmd`, `.command`, and the n8n workflows in `.json`) is under the [MIT License](LICENSE). The guides, skills, references and documents are under [CC BY 4.0](LICENSE-docs.md).

## Credits

Designed and built by Nicolò Bernardi, with Claude Code.
