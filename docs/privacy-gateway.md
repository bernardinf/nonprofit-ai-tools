# The privacy gateway (design)

*Status: design, not yet built. It will be released as code and as n8n and Make workflows.*

## The problem

A small nonprofit that builds an application for the people it serves will usually want a cloud model behind it: local models are slower and less capable, and the hardware to run a good one costs more than most organizations have. But every request sent to a cloud model carries whatever is in it, and an application built around people's lives is full of their names, addresses and circumstances.

In the pilot, participants had two answers, both by hand: scrub a document with the redaction tool before it goes to the cloud, or keep the whole task on a local model. Both break the flow of an application, because a person has to step in each time.

## The idea

Most tasks an AI does inside an application do not need to know who the person is. A thank-you note to a donor needs the amount, the program it supports and the tone the organization uses; it does not need the donor's name or email. These can be put back afterwards, by an ordinary step that involves no AI.

The gateway sits between the application and the model, and does this every time:

1. **It holds the key.** The application never talks to the model directly; only the gateway has the API key.
2. **It strips.** Fixed, non-AI steps remove the fields that identify someone (name, email, phone, address, health or ID numbers) and put a placeholder in their place, such as `[NAME_1]`. Free text, where identifiers hide in sentences, goes through the redaction model first.
3. **It sends only what the task needs.** The model receives the placeholders and the fields the task actually uses.
4. **It checks.** When the answer comes back, the gateway checks that every placeholder survived, unchanged, and that no new personal detail appeared.
5. **It restores.** Fixed steps put the real values back in place of the placeholders. Because this step is not done by AI, names and numbers come back exactly as they were.
6. **It records.** The log says which fields crossed to the model for each request, never their values.
7. **It knows when to stop.** A request it cannot clean with confidence, or an answer that fails the check, goes to a local model or to a person, not to the cloud.

## An example

A donor gives $250 to a literacy program. The application receives the gift with the donor's name, email and a note she wrote. The gateway removes the name and email, runs the note through the redaction model, and sends the model the amount, the program, the cleaned note and the organization's voice. The model writes the thank-you with `[NAME_1]` in it. The gateway checks the placeholder is there, puts the name back, and the message goes to the email address it kept. The model never saw who the donor was.

## Limits

- **Free text.** People write identifying details into notes in ways no tool catches every time. The redaction model reduces this; it does not remove it.
- **Combinations.** Fields that are harmless alone can identify someone together: a postal code, an age and a rare condition. Deciding which fields a task really needs is part of building each application, and it is done with the people the application serves.
- **Logs.** Workflow platforms keep the data of each run by default. The gateway's own log holds no values, and the platform's run history has to be set to keep none, or to keep it only as long as the organization's policy allows.
- **People.** Anything sent outside the organization is read by a person first until the organization has learned what the application does well and badly.
