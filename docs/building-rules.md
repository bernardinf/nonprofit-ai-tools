# Rules for building with AI in a small organization

These are the rules my automations follow, for nonprofits and other small organizations whose information is about real people: clients, members, donors, families. They are written for whoever builds, staff or volunteer, and for the person who decides whether a tool may be used.

## People stay in charge

1. **A person approves everything before it goes out.** A message, a letter, a charge, a submission: the tool prepares it, a person says yes. A yes is a whole answer ("yes", "go ahead"); "ok, wait" or "yes, but…" is not, and nothing is done.
2. **No automated decisions about people's lives.** Eligibility, risk, ending a service: a tool may gather and organize what a person needs to decide, never decide. Anything that suggests someone is at risk goes to a person at once, by a path that is logged and has a fallback.
3. **Saying it is AI.** Someone talking to a tool is told so in its first message.
4. **A way to reach a person, always.** "I want to talk to someone" is honoured at once, and is never left to the model to recognize.

## Rules come before AI, and the model only writes

5. **Fixed rules run first.** Emergencies, requests for a person, people who opted out, limits on hours and amounts are checked by ordinary code, before any model is asked.
6. **The model writes; plain steps act.** Looking up a record, booking a time, sending a message are fixed steps. The model is given their results and writes the words.
7. **Nothing unbacked reaches a person.** A figure, date, address or link in a model's answer must appear in the organization's own sources or in the records looked up. If it does not, the answer is held and a person is asked. A tool that answers from documents shows the passages it used, not everything it searched, and says plainly when the documents do not cover the question.

## Information about people

8. **Each tool sees only what its task needs.** A task that does not need to know who the person is should not be told. Names and contact details are removed before a model is called and put back after, by steps that involve no AI (see [the privacy gateway](privacy-gateway.md)).
9. **Consent is checked on every send.** Before any message goes to a person, the tool reads whether they agreed to that channel. An opt-out is recorded where every tool will see it, at once.
10. **Calendars and logs carry as little as possible.** Initials or record numbers instead of names; never a diagnosis or a reason for a visit. Logs record what was done and which fields were used, never the values.
11. **Data stays in the organization's accounts.** Tools run in the organization's own accounts (its Google Workspace or Microsoft 365, its own workflow server), not in the builder's. Workflow platforms keep a copy of every run by default: turn that off, or keep it only as long as the organization's policy allows.
12. **Check before you start, where the law asks it.** In Quebec, and wherever privacy law calls for it, a privacy impact assessment comes before a tool goes live, along with a check of where the data will be stored.
13. **Test with invented people.** Test data is made up, and says so. Real records never enter a test file, a prompt written for testing, or a repository.

## Small, separate and maintainable

14. **One tool, one job.** Each tool works alone, so it can be removed or replaced without breaking the others. Tools share lists, never code.
15. **No robots logging into other systems.** Connect through official exports, notification emails, calendars or published connections; never through a script that signs in as a person.
16. **Don't rebuild what you already pay for.** Before building, check whether the organization's existing software already does it, and configure that instead.
17. **Failures must reach someone.** A tool that stops working must tell a person, by email or text. A weekly count (forms received against documents made, for instance) catches the failures that make no noise.

## A way to deploy without an engineer

For many small organizations the simplest home for a tool is the office software they already have: one spreadsheet with one script, inside the organization's Google Workspace or Microsoft 365. The spreadsheet holds the tool's settings, its log and its lists; staff can read all of it. The rules of the tool sit in one file that touches no outside service, so they can be tested on their own, with invented data. Where a tool must listen for events from another system, a workflow server (n8n, hosted by the organization) does that one part, with its run history switched off.
