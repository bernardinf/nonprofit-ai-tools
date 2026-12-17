// Checks the model's answer against the knowledge before anything reaches the customer.
const msg = $('Read the message').first().json;
const plan = $('Work out what to do').first().json;
const state = plan.state;
const fr = state.lang === 'fr';

const finish = (o, detail) => [{ json: Object.assign({
  action: 'none', status: 'bot', language: state.lang, state, handoff_reason: '', contact: state.contact,
  transcript: plan.transcript + (plan.transcript ? '\n' : '') + 'Customer: ' + msg.user_text,
  summary: '', detail: detail || {},
}, o) }];

// A. Decided without AI.
if (plan.route !== 'ai') return finish(plan.fixed, { decided_by: 'rules', why: plan.fixed.why || '' });

// B. The model answered. If the call failed or the answer is unreadable, a person takes over.
const item = $('Ask the model').first().json;
const a = modelAnswer(item);
if (!a || !a.reply || !a.intent) {
  return finish(handOver(state, fr, 'The AI step failed (' + modelError(item) + ')', 'unsure'), { decided_by: 'failure' });
}
if (a.language === 'fr' || a.language === 'en') state.lang = a.language;
const french = state.lang === 'fr';
const kb = readKnowledge(rowsOf('Load the knowledge'));

// C. Grounding: every quote must be in the knowledge word for word. Every price, time, duration and large number in
// the reply must be in a quote, and every web or email address must be in the knowledge. A count or a date the
// customer wrote themselves ("a team of 20") may be repeated.
const g = checkGrounding(a.reply, a.quotes, plan.kb_text, '', { customer: plan.customer });
const detail = { decided_by: 'model', intent: a.intent, sources: a.sources, quotes: g.goodQuotes };

if (a.intent === 'answer') {
  if (!g.ok || !g.goodQuotes.length) {
    detail.blocked_reply = a.reply;
    detail.problem = !g.goodQuotes.length ? 'no quote from the knowledge' : (g.badQuotes.length ? 'a quote is not in the knowledge: ' + g.badQuotes[0] : 'figures or addresses with no source: ' + g.unbackedFigures.join(', '));
    return finish(handOver(state, french, 'The bot could not back its answer with the knowledge. Question: "' + msg.user_text + '"', 'unsure'), detail);
  }
  // Name the sources under the answer, from the articles themselves (never from the model).
  const used = (a.sources || []).map(t => kb.byId[String(t).replace(/[\[\]]/g, '')]).filter(Boolean);
  const names = used.map(x => x.title + (x.url ? ' (' + x.url + ')' : ''));
  const footer = names.length ? '\n\n' + (french ? 'Source : ' : 'Source: ') + names.join('; ') : '';
  return finish({ reply: a.reply + footer }, detail);
}

// Anything that is not an answer must not carry facts: a figure or an address with no source means the model slipped one in.
if (!g.ok) {
  detail.blocked_reply = a.reply;
  detail.problem = 'figures or addresses with no source: ' + g.unbackedFigures.join(', ');
  return finish(handOver(state, french, 'The bot could not back its answer with the knowledge. Question: "' + msg.user_text + '"', 'unsure'), detail);
}

if (a.intent === 'not_covered' || a.intent === 'person') {
  const reason = a.handoff_reason || (a.intent === 'person' ? 'The customer needs a person' : 'A question the knowledge does not cover: "' + msg.user_text + '"');
  // "person" (upset, a safety matter, wants a person): the team is told at once, even before the bot knows how to
  // reach the customer. "not_covered": the team is told once the customer has said how to reach them.
  const h = handOver(state, french, reason, a.intent === 'person' ? 'person' : undefined);
  // Keep the model's own sentence (it says what it cannot answer), then add the offer or the confirmation.
  return finish(Object.assign(h, { reply: a.reply.trim() + ' ' + h.reply }), detail);
}

return finish({ reply: a.reply }, detail);
