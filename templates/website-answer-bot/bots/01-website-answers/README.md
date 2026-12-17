# 01 Website answer bot

A visitor to the website of Les Érables Community Centre (fictional, Montreal) asks a question. The bot answers only from the centre's own articles and names its source. A code step checks the figures and addresses in each answer against the sentences it quotes. When it cannot answer, or the visitor asks for a person, it takes an email or phone number and tells the team. English and French. 28 local tests.

## Try it

1. "How much is a drop-in yoga class?" It answers $8 for members and $12 for others, and names the source article.
2. "Do you have showers?" Not in the articles: it says so and offers the team.
3. "Can I talk to a person?" It asks for an email, with no AI call. Type an email: the team is told. Ask another question: the bot still answers. Ask for a person again: it says the team already has the request, and sends no second email.
4. "Combien coûte la Grande salle pour un samedi ?" It answers in French, from the English article.
5. "Is there parking?" The article says there is no car parking at the centre, and the model is told to answer from it. No code checks a yes or a no (see below).
6. "We are a group of 20, which room fits us?" The answer may repeat the 20. A price must still come from an article.

## How it works

1. **Read the message**: the chat message becomes one fixed shape.
2. **Load this chat so far**: this chat's rows in `sc_turns`.
3. **Load the knowledge**: the twelve articles in `sc_kb`.
4. **Work out what to do**: rules first. A fixed reply, or a request for the model.
5. **Ask the model**: one call. The answer comes back as JSON: intent, reply, the articles used, and the exact sentences relied on.
6. **Check the answer and decide**: each quoted sentence must be in an article word for word. Every price, percentage, clock time, duration and number above 10 in the reply must be in a quote, and every web or email address must be in the articles. Otherwise the reply is replaced and the visitor is asked how the team can reach them.
7. **What happens next?**: a handoff is recorded in `sc_handoffs` and emailed to the team, once per reason in a chat.
8. **Choose what to send**, **Save this turn**, **Send the reply**.

## What keeps it safe

- The model may only use the articles, and must quote them.
- A code step refuses a figure or an address that is not backed (next section).
- "I want a person" is caught by rules, in English and French.
- The centre's own address or phone number in a question is not taken as the visitor's contact.
- A model failure ends with the visitor asked for a contact, not with an error.
- The greeting says it is an AI.
- Every turn is saved, with what was blocked.

## What the answer check proves, and what it does not

It proves:

- Each quoted sentence is in an article, word for word.
- Each price, percentage, clock time, duration ("2 hours", "30 days") and number above 10 in the reply is in a quoted sentence. French and English forms match: "1 150 $" and "$1,150", "17 h 30" and "5:30 p.m.".
- Each web or email address in the reply is in the articles or in what the visitor wrote.
- A plain number the visitor wrote ("a team of 20", "December 15") may be repeated. It never backs a price, a percentage, a time or a duration.

It does not catch:

- A right figure attached to the wrong thing. "The Studio costs $40 per hour" passes when the room-prices sentence is quoted, though $40 is the Salle Rivière's price. So does "5:00 a.m." when the article says 5:00 p.m.
- Small bare numbers. "The computer room has 9 computers" passes: numbers of 10 or less are checked only with a currency, a percent sign or a time unit.
- Yes, no and wording. "Parking is free", "dogs are welcome", a promise: nothing in code checks these. They rest on the prompt, and on someone reading the saved chats.
- Sums. "Three drop-in sessions would be $24" is blocked, although it is right, because 24 is in no article.

## How a handoff works

- The visitor asks for a person, or the bot cannot answer: the bot asks for an email or phone number. When it arrives, the team gets one email and a row in `sc_handoffs`.
- The model marks the message as a matter for a person (upset, a complaint, a safety matter): the team is told at once, with "not given yet" as the contact. The bot still asks for a contact, and a second notice follows when it arrives.
- The team is told once per reason in a chat. Asking again gets "the team already has your request". A new question the bot cannot answer is a new reason and a new email.
- The bot keeps answering after a handoff. On a website chat the team replies by email, not in the chat.
- "How can we reach you?" stands for the visitor's next two messages, then lapses. An email typed later, about something else, does not complete the old handoff.
- If the model is down, each visitor is asked for a contact. The team hears of it only when a visitor leaves one.

## What stands in for what

| Demo piece | In a real build | What the organization provides |
|---|---|---|
| `sc_kb` articles | Its website or information pages, exported and refreshed on a schedule | The pages; who keeps them current |
| n8n's hosted chat page | The `@n8n/chat` widget on its site, or an existing chat tool (Crisp, Chatwoot) calling n8n | A place to paste a script. Wix and Webflow need a paid plan for custom code |
| `sc_handoffs` and the email | Its shared inbox or helpdesk | An address |
| `sc_turns` | Stays | Nothing |

## What a real build changes

- The articles. With more than about 30, the bot needs a search step to pick the relevant ones.
- The widget's allowed origin is set to the organization's domain (it is `*` here).
- A limit on messages per visitor, since the chat address is public.
- The tone and the list of topics that always go to a person.

## Questions to settle before building one

1. Where is the content the bot should answer from? Who keeps it current?
2. How many pages or articles? Are any out of date or in conflict?
3. Which topics must always go to a person?
4. Where do handoffs go, and how fast does someone answer? Outside business hours?
5. Which website platform, and can we add a script to it?
6. Which languages?
7. Should the bot collect anything (email, phone, company) and when?
8. What does a good answer look like? Can you give 20 real questions with the right answers?
9. How will we measure it: share of chats answered without a person, wrong answers found in review?
10. Who reviews the saved chats in the first weeks?

## Not built

- A search step for a large set of articles.
- Automatic refresh of the articles from a website.
- A per-visitor message limit. One chat is passed to the team after 40 messages in a day, but a visitor can open a new chat.
- An error workflow. If a step crashes inside n8n, the visitor sees an error, nothing is saved and nobody is told.
- A notice when the handoff email fails to send. The row is still in `sc_handoffs`.
- Streaming replies.
