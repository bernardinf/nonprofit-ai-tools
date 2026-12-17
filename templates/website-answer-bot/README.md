# Website answer bot (n8n template)

A chat bot for an organization's website that answers only from the organization's own pages, names its source, and passes the visitor to a person when it cannot answer or is asked to. Its demo organization is Les Érables Community Centre, a fictional community centre in Montreal; the bot answers in English and French.

The bot is a working n8n workflow, written by a small Python file from a shared kit, with 28 tests that run on your own computer at no cost. How the bot behaves, what its checks prove and what they do not are in [`bots/01-website-answers/README.md`](bots/01-website-answers/README.md).

## Rules it follows

- **Rules before AI.** "I want a person", contact details, empty or very long chats are handled by code. They never reach the model.
- **The model only writes.** Looking things up and recording a handoff are plain steps; the model is given their results.
- **Nothing unbacked reaches the visitor.** Every price, time, date, duration and number above 10 in a reply must appear in a sentence the model quotes from the organization's pages, and every web or email address must be one the pages or the visitor gave. Otherwise the reply is held, and the visitor is asked how the team can reach them.
- **A person is always reachable,** and the team is told once per request, not on every message.
- **It says it is an AI** in its first message.
- **Every turn is saved,** with what the model wanted to say when it was blocked, so someone can review the chats.

These rules, and the others the Blueprint follows, are in [`docs/building-rules.md`](../../docs/building-rules.md).

## What is here

- `bots/01-website-answers/`: the bot. `bot.py` holds its workflow and the demo organization's twelve articles; `plan.js` and `decide.js` are its two decision steps; `test.mjs` its tests.
- `kit/`: what the bot is built from. `kit.py` holds the node helpers and the steps every chat bot shares; `lib.js` the JavaScript helpers, including the check of figures and addresses; `tables.py` the data tables.
- `dist/`: the built workflows, ready to import into n8n: `00-setup.json` creates the tables and loads the demo articles, `01-website-answers.json` is the bot. Written by `python build.py`; never edit them by hand.
- `tools/`: build and test tools.

## Use it

1. Import `dist/00-setup.json` and `dist/01-website-answers.json` into n8n (tested on version 2.35, which has the Data tables it uses). Run the set-up workflow once.
2. Connect an OpenAI credential to the step "Ask the model", and a Gmail credential to "Email the team".
3. Replace the demo articles with your organization's own: edit `KB` in `bots/01-website-answers/bot.py` and the description of the organization in `plan.js`, set `ALERT_TO` in `kit/kit.py` to your team's address, then run `python build.py` and import again.
4. Publish the bot, and try it on n8n's chat page before putting the chat widget on your site.

The model is set in one place, `MODEL` in `kit/kit.py`. It is gpt-4.1-mini, which OpenAI retires on 2027-01-14: change it before then.

## Test it on your computer

Nothing here touches a live n8n or spends anything: a private n8n runs on your computer, with a stand-in for the AI model.

1. Start the private n8n: `node tools/local-n8n.mjs` (http://127.0.0.1:5690). The first time, once it is up: `node tools/local-setup.mjs`.
2. Start the stand-in model: `node tools/mock-llm.mjs` (http://127.0.0.1:5692).
3. Build: `python build.py`. Check the Code steps parse: `node tools/syntax-check.mjs`.
4. Deploy locally: `node tools/deploy-local.mjs`. Sending steps with no account connected are switched off.
5. Create the tables and load the demo data: `curl -s -X POST http://127.0.0.1:5690/webhook/support-bots-setup`.
6. Test: `node tools/test.mjs`. It should end with "28 passed, 0 failed".

`node tools/last-run.mjs "01"` shows the latest run of the bot step by step, with errors.

## Where it comes from

It is the base of a set of support bots I built and tested for small organizations in 2026, adapted here to a community centre. The tests check the bot's own rules with scripted model answers; the original bot was also tried with the real model.
