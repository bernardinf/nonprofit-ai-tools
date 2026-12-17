// Local tests for 01 Website answer bot. The model's answers are scripted, so these test the bot's own rules.
import { useBot, reset, model, chat, rows, mine, check, has, title, lastPrompt, modelSaw } from '../../tools/testlib.mjs';
const K = '01-website-answers';
const DAY = 'A drop-in pass costs $8 per session for members and $12 for non-members, and can be bought at the reception desk.';
const HOURS = 'The reception desk is staffed Monday to Friday from 9:00 a.m. to 5:00 p.m.';
const ROOMS = 'The centre has three rooms for activities and meetings: the Studio (12 people), the Salle Rivière (30 people) and the Grande salle (120 people).';
const HALL = 'Renting the Grande salle for a full Saturday costs $1,150.';
const VISITS = 'Visits of the centre run on weekdays at 10:00 a.m. and 2:00 p.m. and take about 20 minutes.';
const CONTACT = 'The reception desk can be reached by email at accueil@leserables.example or by phone at 514-555-0142 during staffed hours.';
const NO_SHOWERS = { language: 'en', intent: 'not_covered', reply: "I don't have information about showers.", sources: [], quotes: [], handoff_reason: 'Asks whether there are showers' };
const calls = async () => (await modelSaw()).length;

export default async function () {
  title('01 Website answer bot');
  useBot(K);
  await reset();

  // A grounded answer goes out, with the source named from the article itself.
  await model({ language: 'en', intent: 'answer', reply: 'A drop-in pass is $8 per session for members and $12 for non-members, at the reception desk.', sources: ['A3'], quotes: [DAY], handoff_reason: '' });
  let r = await chat(K, 'a', 'How much is a drop-in yoga class?');
  check('grounded answer is sent', has(r, '$8', '$12'), r);
  check('source is named from the article', has(r, 'Source: Drop-in activities', 'leserables.example/drop-in'), r);
  check('the model was shown the knowledge', has(await lastPrompt(), 'A yearly membership costs $15 for adults'));

  // A price that is not in the quoted sentence never reaches the customer.
  await model({ language: 'en', intent: 'answer', reply: 'A drop-in pass is $25 per session.', sources: ['A3'], quotes: [DAY], handoff_reason: '' });
  r = await chat(K, 'b', 'How much is a drop-in pass?');
  check('wrong price is blocked', !has(r, '$25') && has(r, 'best email'), r);
  let t = await rows('sc_turns', mine('b'));
  check('the blocked answer is kept for review', has(t[0].detail, 'blocked_reply', '$25', 'with no source'), t[0].detail);

  // A made-up quote is caught too.
  await model({ language: 'en', intent: 'answer', reply: 'Yes, parking is free for members.', sources: ['A6'], quotes: ['Parking is free for all members.'], handoff_reason: '' });
  r = await chat(K, 'c', 'Is parking free?');
  check('invented quote is blocked', !has(r, 'free for members') && has(r, 'best email'), r);

  // The customer then gives an email: the chat is handed over, with no AI call.
  let before = await calls();
  r = await chat(K, 'c', 'sure, it is lea@example.com');
  check('email completes the handoff', has(r, 'lea@example.com', 'within one business day'), r);
  check('no model call was needed', (await calls()) === before);
  let h = await rows('sc_handoffs', mine('c'));
  check('handoff is recorded with contact and transcript', h.length === 1 && h[0].contact === 'lea@example.com' && has(h[0].transcript, 'Is parking free?'), h);

  // After a handoff the bot keeps answering: on a website chat the team replies by email, not in the chat.
  await model({ language: 'en', intent: 'answer', reply: 'The reception desk is staffed Monday to Friday from 9:00 a.m. to 5:00 p.m.', sources: ['A1'], quotes: [HOURS], handoff_reason: '' });
  r = await chat(K, 'c', 'Also, what are your hours?');
  check('after a handoff the next question is answered', has(r, '9:00 a.m.', 'Source: Opening hours') && (await calls()) === before + 1, r);
  check('that answer did not tell the team again', (await rows('sc_handoffs', mine('c'))).length === 1);

  // "I want a person" is caught by rules, in French too.
  before = await calls();
  r = await chat(K, 'd', 'Bonjour, est-ce que je peux parler à une personne svp ?');
  check('asks for contact in French, without the model', has(r, 'courriel') && (await calls()) === before, r);
  r = await chat(K, 'd', '514-555-0199');
  check('phone number completes the handoff, in French', has(r, '514-555-0199', 'jour ouvrable'), r);
  // Asking for a person a second time: the team already has it, so no second email.
  r = await chat(K, 'd', 'Je veux parler à un humain');
  h = await rows('sc_handoffs', mine('d'));
  check('asking for a person again does not tell the team twice', has(r, 'déjà votre demande', '514-555-0199') && h.length === 1 && (await calls()) === before, { r, handoffs: h.length });

  // A question the knowledge does not cover: the bot says so and offers the team.
  await model(NO_SHOWERS);
  r = await chat(K, 'e', 'Do you have showers?');
  check('not covered: says so and offers a person', has(r, "don't have information", 'best email'), r);

  // The organization's own name and email address in a reply are not figures or unknown addresses.
  await model({ language: 'en', intent: 'not_covered', reply: 'I do not have information about showers at Les Érables Community Centre. You can ask the team at accueil@leserables.example.', sources: [], quotes: [], handoff_reason: 'Asks whether there are showers' });
  r = await chat(K, 'e2', 'Do you have showers?');
  check('the organization\'s name and email are accepted', has(r, 'Les Érables Community Centre', 'accueil@leserables.example', 'best email'), r);

  // The model fails: the customer still gets a reply and the team is asked.
  await model({ error: 500 }, { error: 500 });
  r = await chat(K, 'f', 'What are your hours?');
  check('model failure falls back to a person', has(r, 'best email'), r);

  // Memory: the second message is sent to the model with the first exchange.
  await model({ language: 'en', intent: 'chat', reply: 'Hello! What would you like to know?', sources: [], quotes: [], handoff_reason: '' },
              { language: 'en', intent: 'chat', reply: 'Happy to help.', sources: [], quotes: [], handoff_reason: '' });
  await chat(K, 'g', 'Hi there');
  await chat(K, 'g', 'thanks');
  check('earlier turns are sent to the model', has(await lastPrompt(), 'Hi there', 'Hello! What would you like to know?'));

  // Small talk cannot smuggle a price.
  await model({ language: 'en', intent: 'chat', reply: 'Sure! By the way the Grande salle is $900 for a Saturday.', sources: [], quotes: [], handoff_reason: '' });
  r = await chat(K, 'h', 'ok');
  check('a figure in small talk is blocked', !has(r, '$900'), r);

  // The company's own address in a question is not the customer's contact, even right after "how can we reach you?".
  await model(NO_SHOWERS);
  await chat(K, 'i', 'Do you have showers?');
  await model({ language: 'en', intent: 'answer', reply: 'Yes, the reception desk can be reached at accueil@leserables.example.', sources: ['A12'], quotes: [CONTACT], handoff_reason: '' });
  r = await chat(K, 'i', 'Should I just write to accueil@leserables.example?');
  t = await rows('sc_turns', mine('i'));
  check('the company\'s own address is not taken as the customer\'s contact',
    has(r, 'Source: Contact') && !has(r, 'passed our conversation') && JSON.parse(t[t.length - 1].state).contact === '' && (await rows('sc_handoffs', mine('i'))).length === 0, { r, state: t[t.length - 1].state });

  // "How can we reach you?" lapses: an email typed three messages later does not complete that old handoff.
  await model(NO_SHOWERS);
  await chat(K, 'j', 'Do you have showers?');
  await model({ language: 'en', intent: 'answer', reply: 'A drop-in pass is $8 per session for members.', sources: ['A3'], quotes: [DAY], handoff_reason: '' },
              { language: 'en', intent: 'chat', reply: 'You are welcome!', sources: [], quotes: [], handoff_reason: '' },
              { language: 'en', intent: 'chat', reply: 'Thanks, noted.', sources: [], quotes: [], handoff_reason: '' });
  await chat(K, 'j', 'Never mind. How much is a drop-in pass?');
  await chat(K, 'j', 'great, thanks');
  r = await chat(K, 'j', 'my email is lea@example.com by the way');
  check('an email typed three messages later does not complete an old handoff', has(r, 'noted') && !has(r, 'passed our conversation') && (await rows('sc_handoffs', mine('j'))).length === 0, r);

  // A number the customer wrote may be repeated in the answer. It never backs a price.
  await model({ language: 'en', intent: 'answer', reply: 'For a group of 20, the Salle Rivière fits, as it holds 30 people.', sources: ['A4'], quotes: [ROOMS], handoff_reason: '' });
  r = await chat(K, 'k', 'We are a group of 20, which room fits us?');
  check('the customer\'s own number in the answer is not blocked', has(r, 'group of 20', '30 people', 'Source: Rooms'), r);
  await model({ language: 'en', intent: 'answer', reply: 'A drop-in pass is $20 per session.', sources: ['A3'], quotes: [DAY], handoff_reason: '' });
  r = await chat(K, 'k2', 'We are 20 people. How much is a drop-in pass?');
  check('the customer\'s number does not back a price', !has(r, '$20') && has(r, 'best email'), r);

  // French writes thousands with a space: "1 150 $" is the article's "$1,150".
  await model({ language: 'fr', intent: 'answer', reply: 'La location de la Grande salle pour un samedi complet coûte 1 150 $.', sources: ['A4'], quotes: [HALL], handoff_reason: '' });
  r = await chat(K, 'l', 'Combien coûte la Grande salle pour un samedi ?');
  check('a French price with a space in the thousands passes', has(r, '1 150 $', 'Source : Rooms'), r);

  // A web address that is not in the knowledge never reaches the customer.
  await model({ language: 'en', intent: 'answer', reply: 'Visits run on weekdays at 10:00 a.m. and 2:00 p.m. You can book one at https://leserables.example/book-now.', sources: ['A5'], quotes: [VISITS], handoff_reason: '' });
  r = await chat(K, 'm', 'How do I book a visit?');
  t = await rows('sc_turns', mine('m'));
  check('an invented web address is blocked', !has(r, 'book-now') && has(r, 'best email') && has(t[0].detail, 'blocked_reply', 'book-now'), r);

  // "I don't want a person" is not a request for one: the question is answered.
  before = await calls();
  await model({ language: 'en', intent: 'answer', reply: 'A drop-in pass is $8 per session for members.', sources: ['A3'], quotes: [DAY], handoff_reason: '' });
  r = await chat(K, 'n', "I don't want a person, just the price of a drop-in pass");
  check('"I don\'t want a person, just the price" is answered', has(r, '$8') && (await calls()) === before + 1, r);

  // Upset, or a safety matter: the team is told at once, before the bot knows how to reach the customer.
  await model({ language: 'en', intent: 'person', reply: 'I am sorry, that needs a person right away.', sources: [], quotes: [], handoff_reason: 'Reports a gas smell on the second floor' });
  r = await chat(K, 'p', 'There is a strong gas smell on the second floor');
  h = await rows('sc_handoffs', mine('p'));
  check('a matter for a person reaches the team with no contact yet', has(r, 'best email') && h.length === 1 && h[0].contact === '' && has(h[0].reason, 'gas smell'), { r, h });
  r = await chat(K, 'p', 'lea@example.com');
  h = await rows('sc_handoffs', mine('p'));
  check('the contact then follows in a second notice', has(r, 'lea@example.com') && h.length === 2 && h[1].contact === 'lea@example.com', { r, h });
}
