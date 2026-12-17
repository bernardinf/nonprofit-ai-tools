
// ---------------------------------------------------------------------------------------------
// Shared helpers. The same block sits at the bottom of every Code node in these bots.
// ---------------------------------------------------------------------------------------------

// Lower case, accents removed, spaces collapsed: for comparing text, never for showing it.
function norm(s) {
  return String(s === undefined || s === null ? '' : s).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
    .replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/\s+/g, ' ').trim();
}
function parseJson(s, fallback) { try { return JSON.parse(s); } catch (e) { return fallback; } }
function findEmail(t) { const m = String(t || '').match(/[a-z0-9._%+-]+@[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}/i); return m ? m[0].toLowerCase() : ''; }
function findPhone(t) {
  const m = String(t || '').match(/(\+?\d[\d\s().-]{8,16}\d)/);
  if (!m) return '';
  const d = m[1].replace(/\D/g, '');
  if (d.length === 10 || (d.length === 11 && d[0] === '1')) return d.slice(-10).replace(/(\d{3})(\d{3})(\d{4})/, '$1-$2-$3');
  return m[1].startsWith('+') && d.length >= 8 && d.length <= 15 ? '+' + d : '';      // a number from another country, kept as typed
}
// Keeps how to reach the customer, and says whether this message gave it. An address or number that is the
// company's own (it is in `ownText`, usually the knowledge) is not the customer's: "is hello@company.com the
// right address?" is a question. A newer phone replaces an older phone, never an email.
function keepContact(state, msg, ownText) {
  const own = norm(ownText);
  const digits = v => String(v || '').replace(/\D/g, '');
  if (msg.email && !own.includes(msg.email)) { state.contact = msg.email; return true; }
  if (msg.phone && !/@/.test(state.contact || '') && !digits(own).includes(digits(msg.phone))) { state.contact = msg.phone; return true; }
  return false;
}
// "I want a person", in English and French. Checked in code so it never depends on the model.
function wantsPerson(t) {
  // The words must ask for a human, not merely mention one: "How do I add a person to my account?" is a question,
  // "I am a sales representative" is a job, and "I don't want a person" is a no.
  const n = norm(t);
  if (/\b(don't|dont|do not|not|no need|never|pas|sans)\b[^.!?,;]{0,30}\b(person|human|agent|someone|somebody|personne|humain|quelqu'un|conseiller)\b/.test(n)) return false;
  return /\b(a human|real person|real human|live agent|human agent|someone real|un humain|vraie? personne)\b/.test(n)
    || /\b(speak|talk|chat) (to|with) (a |an |the |your |some)?(person|someone|somebody|agent|human|member of|staff|manager|representative|supervisor)/.test(n)
    || /\b(want|need|get me|give me|prefer|transfer me to|connect me (to|with)|pass me to) (a |an |to a |to an )?(person|agent|human|representative)\b/.test(n)
    || /\b(person|agent|human|representative|personne|humain) (please|svp|s'il vous plait)/.test(n)
    || /\b(call me back|can someone call|have someone call|rappelez-moi|rappelle-moi)\b/.test(n)
    || /\b(parler|discuter|ecrire) (a|avec) (une personne|quelqu'un|un agent|un employe|un membre|un conseiller|un responsable|un representant)/.test(n)
    || /\b(veux|voudrais|faut|besoin d') ?(une personne|un agent)\b/.test(n);
}
// A plain yes: the whole message is a yes, with at most polite words around it. "Yes but only the jacket",
// "ok, how much is that?" and "ok never mind" are not a yes: they go on as ordinary messages and the question lapses.
// "Ok thanks" is not a yes either: it reads as "noted" as often as "do it".
// (Lists live inside functions: this file is pasted into each step, sometimes below the code that uses it.)
function yesStrong() { return ['yes', 'yep', 'yup', 'yeah', 'oui', 'ouais', 'i confirm', 'je confirme', 'confirmed', 'confirme', 'confirm', 'go ahead', 'please do', 'do it', 'do that',
  'open it', 'book it', 'send it', 'allez-y', 'vas-y', 'faites-le', 'absolutely', 'of course', 'bien sur', 'correct', "that's right", 'that is right', 'exactly', 'exactement', 'exact', "c'est ca", 'envoyez', 'envoie', 'send']; }
function yesWeak() { return ['okay', 'ok', 'sure', "d'accord", 'daccord', "c'est bon", "c'est correct", 'parfait', 'perfect', 'sounds good', 'looks good', 'that works']; }
function yesPolite() { return ['please', 'thank you', 'thanks', 'merci beaucoup', 'merci', 'svp', "s'il vous plait"]; }
function saysYes(t) {
  if (/\?/.test(String(t || ''))) return false;
  let n = norm(t).replace(/[^a-z' -]+/g, ' ').replace(/\s+/g, ' ').trim();
  if (!n || n.length > 60) return false;
  const eat = list => { const w = list.find(p => n === p || n.startsWith(p + ' ')); if (w) n = n.slice(w.length).trim(); return !!w; };
  let strong = 0, weak = 0, polite = 0;
  while (n) {
    if (eat(yesStrong())) strong++; else if (eat(yesWeak())) weak++; else if (eat(yesPolite())) polite++; else return false;
  }
  return strong > 0 || (weak > 0 && polite === 0);
}
// A no: the message starts with one. "No wait, yes" is a no; so is "never mind".
function saysNo(t) {
  return /^(no|nope|nah|non|not now|not yet|never ?mind|cancel|stop|forget it|pas maintenant|pas tout de suite|laisse[zr]? (faire|tomber)|annule[zr]?)\b/.test(norm(t).replace(/[^a-z' -]+/g, ' ').trim());
}
function looksFrench(t) {
  const n = ' ' + norm(t).replace(/[?!.,;:]+/g, ' ') + ' ';
  const hits = [' je ', ' j\'', ' est-ce ', ' bonjour', ' merci', ' vous ', ' pour ', ' avec ', ' une ', ' des ', ' mon ', ' ma ', ' quel', ' combien', ' ou est ', ' commande', ' s\'il ', ' svp', ' c\'est ', ' pas ', ' besoin ', ' voudrais ', ' peux ', ' pouvez ',
    ' le ', ' la ', ' les ', ' un ', ' du ', ' de ', ' au ', ' et ', ' en ', ' est ', ' il ', ' dans ', ' depuis ', ' chez ', ' vos ', ' votre ', ' avez', ' parler ', ' sont ', ' que ']
    .filter(w => n.includes(w)).length;
  // Two French words, or one with an accent in the message, or a message that opens with a French greeting.
  return hits >= 2 || (/[àâçéèêëîïôûùœ]/i.test(String(t || '')) && hits >= 1) || /^ (bonjour|bonsoir|salut|allo|merci|oui) /.test(n);
}
function nowHere() { return DateTime.now().setZone('%TZ%'); }

// Rows of a data table step, whether it found any or not.
function rowsOf(nodeName) {
  let items = [];
  try { items = $(nodeName).all(); } catch (e) { items = []; }
  return items.map(i => i.json).filter(r => r && r.id !== undefined && r.id !== null && !r.error);
}

// One line of text. A customer's message is stored in the transcript on one line, so nobody can type a line
// break followed by "Bot: ..." and have it read later as the bot's own words.
function oneLine(s) { return String(s === undefined || s === null ? '' : s).replace(/\s+/g, ' ').trim(); }

// The conversation so far, from this chat's rows in the sc_turns table.
function readChat(rows) {
  const turns = rows.slice().sort((a, b) => a.id - b.id);
  const last = turns[turns.length - 1] || null;
  const recent = turns.slice(-8);
  const messages = [];
  for (const r of recent) {
    if (r.user_text) messages.push({ role: 'user', content: String(r.user_text) });
    if (r.reply) messages.push({ role: 'assistant', content: String(r.reply) });
  }
  const transcript = turns.slice(-12).map(r => 'Customer: ' + oneLine(r.user_text) + (r.reply ? '\nBot: ' + r.reply : '')).join('\n');
  const state = last ? (parseJson(last.state, {}) || {}) : {};
  const hoursAgo = r => { const at = DateTime.fromISO(String(r.createdAt || '')); return at.isValid ? DateTime.now().diff(at, 'hours').hours : 0; };
  // The length of a chat is counted over the last 24 hours, so a customer who comes back next week is not turned away.
  const count = turns.filter(r => hoursAgo(r) < 24).length;
  // A chat handed to a person stays with them for 12 hours, or until staff set its status back to "bot".
  const withPerson = !!last && last.status === 'with a person' && hoursAgo(last) < 12;
  return { turns, last, count, messages, transcript, state, withPerson };
}
// Knowledge articles as one block of text the model reads, each with a short tag like [A3].
function readKnowledge(rows) {
  const articles = rows.slice().sort((a, b) => String(a.article_id).localeCompare(String(b.article_id), 'en', { numeric: true }));
  const text = articles.map(a => '[' + a.article_id + '] ' + a.title + '\n' + a.body).join('\n\n');
  const byId = {};
  for (const a of articles) byId[String(a.article_id)] = a;
  return { articles, text, byId };
}

// The model's answer as an object, or null if the call failed or the answer is not valid JSON.
function modelAnswer(item) {
  if (!item || item.error) return null;
  try { return JSON.parse(item.choices[0].message.content); } catch (e) { return null; }
}
function modelError(item) {
  if (!item) return 'no answer from the model';
  if (item.error) return 'the model call failed: ' + (item.error.message || JSON.stringify(item.error)).slice(0, 200);
  return 'the model answer could not be read';
}

// Every figure that matters in a text: money, percentages, clock times, durations, dates and any number above 10.
// A figure is "marked" when it carries a sign or a unit ($, %, a.m., hours, days...): those are always checked.
// Small bare numbers ("2 options", "step 3") are left alone.
function numberWords() { return { two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, ten: 10, deux: 2, trois: 3, quatre: 4, cinq: 5, sept: 7, huit: 8, neuf: 9, dix: 10 }; }
function unitWords() { return '(?:business |working |calendar )?(?:hours?|heures?|minutes?|min|days?|jours?|weeks?|semaines?|months?|mois|years?|ans?)'; }
function figuresOf(text) {
  const out = [];
  // "1 400 $" is one number: French writes thousands with a space (plain, no-break or narrow).
  const t = String(text || '').replace(/[\u00a0\u202f]/g, ' ').replace(/(\d) (?=\d{3}(?: \d{3})*(?:,\d{1,2})?\s?(?:\$|€|dollars?\b|cad\b))/gi, '$1');
  const re = new RegExp('(\\$\\s?)?(\\d+(?:[.,:]\\d+)*)([\\s-]?(?:\\$|%|€|cad\\b|usd\\b|dollars?\\b|am\\b|pm\\b|a\\.m\\.|p\\.m\\.|h\\b|(?:' + unitWords() + ')\\b))?', 'gi');
  let m;
  while ((m = re.exec(t)) !== null) {
    const raw = m[2];
    const marked = !!(m[1] || m[3]) || /[.,:]/.test(raw);
    let n = raw;
    if (/:/.test(n)) n = n.replace(':', '.');                                        // 9:30 -> 9.30
    n = /,\d{2}$/.test(n) ? n.replace(/\./g, '').replace(',', '.') : n.replace(/,/g, '');   // 16,50 -> 16.50 ; 1,250 -> 1250
    const value = parseFloat(n);
    if (!isNaN(value)) out.push({ value, marked });
  }
  // "two hours" backs "2 hours": a small number written as a word, when a unit follows it.
  const words = new RegExp('\\b(' + Object.keys(numberWords()).join('|') + ')[\\s-](?:' + unitWords() + ')\\b', 'gi');
  while ((m = words.exec(norm(t))) !== null) out.push({ value: numberWords()[m[1]], marked: true });
  return out;
}
function figuresIn(text) { return figuresOf(text).filter(f => f.marked || f.value > 10).map(f => f.value); }
// The same clock time written the other way, so a French article backs an English answer and the reverse:
// "17 h 30" backs "5:30 p.m.", and "5:30 p.m." backs "17 h 30".
function timeVariants(text) {
  const out = [];
  const t = String(text || '');
  let m;
  const fr = /\b(\d{1,2})\s?h\s?(\d{2})?\b/gi;
  while ((m = fr.exec(t)) !== null) {
    const h = Number(m[1]), mm = Number(m[2] || 0);
    if (h > 23 || mm > 59) continue;
    const h12 = h % 12 || 12;
    out.push(h12, h12 + mm / 100, h + mm / 100);
  }
  const en = /\b(\d{1,2})(?::(\d{2}))?\s?(a\.?m\.?|p\.?m\.?)/gi;
  while ((m = en.exec(t)) !== null) {
    const h = Number(m[1]), mm = Number(m[2] || 0);
    if (h > 12 || mm > 59) continue;
    const h24 = /^p/i.test(m[3]) ? (h % 12) + 12 : h % 12;
    out.push(h24, h24 + mm / 100);
    if (mm) out.push(mm);
  }
  return out;
}

// Is the reply backed by its sources? Each quote must be in the source text word for word. Every figure in the
// reply must appear in a quote or in the facts (`allowedText`). Every web or email address in it must be one the
// sources or the customer gave. `opts.customer` is what the customer wrote: it may back a plain count or date
// they gave ("a team of 20", "December 15"), never a price, a percentage, a time or a duration.
// `opts.company` replaces the company name where one workflow serves several companies.
function checkGrounding(reply, quotes, sourceText, allowedText, opts) {
  const o = opts || {};
  const src = norm(sourceText);
  const good = [], bad = [];
  // A quote is good when it is in the source word for word. Models also shorten a long sentence: with "..."
  // between the pieces, or by joining the start of a sentence to the clause that matters. That is accepted when
  // every piece is in the source, or the quote is at most three runs of three or more words, in order, from one
  // paragraph. Quoting that whole paragraph would have been accepted too, so nothing new gets through.
  const paragraphs = String(sourceText || '').split(/\n+/).map(norm).filter(Boolean);
  const stitched = piece => {
    const w = piece.split(' ');
    return paragraphs.some(par => {
      let i = 0, from = 0, runs = 0;
      while (i < w.length) {
        let k = w.length - i, at = -1;
        for (; k >= 3; k--) { at = par.indexOf(w.slice(i, i + k).join(' '), from); if (at !== -1) break; }
        if (at === -1 || ++runs > 3) return false;
        from = at + w.slice(i, i + k).join(' ').length;
        i += k;
      }
      return true;
    });
  };
  for (const q of (quotes || [])) {
    const parts = String(q || '').split(/\s*(?:\.{3,}|…|\[…\])\s*/).map(x => norm(x).replace(/^["' ]+|["' .]+$/g, '')).filter(Boolean);
    if (parts.length && parts.every(x => x.length >= 8 && (src.includes(x) || stitched(x)))) good.push(q); else if (norm(q)) bad.push(q);
  }
  let text = String(reply || '');
  // Not figures: an article tag the model repeats ("see [A11]"), and the number in the organization's own name ("Studio 54").
  text = text.replace(/\[[A-Z][\w-]*\]/g, ' ').replace(/\b[A-Z]{1,2}\d{1,3}\b/g, ' ');
  for (const bit of (String(o.company || "%COMPANY%").match(/\S+\s\d+|\d+\s\S+/g) || [])) {
    text = text.replace(new RegExp(bit.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'gi'), ' ');
  }
  // Addresses: each one must be known. Numbers inside an address are not figures.
  const ADDRESS = /[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}|https?:\/\/[^\s)]+|\bwww\.[^\s)]+|\b[a-z0-9-]+\.(?:example|com|ca|org|net|io|co|app|link|ly|me)\b[^\s)]*/gi;
  const known = norm(sourceText + ' ' + (allowedText || '') + ' ' + (o.customer || ''));
  const unknownAddresses = (text.match(ADDRESS) || []).map(a => a.replace(/[.,;:!?]+$/, '')).filter(a => !known.includes(norm(a).replace(/^www\./, '')));
  const backing = good.join(' ') + ' ' + (allowedText || '');
  // On the backing side every number counts, small ones too: "2 to 5 business days" backs "5 days".
  const allowed = figuresOf(backing).map(f => f.value).concat(timeVariants(backing));
  const own = figuresOf(o.customer || '').map(f => f.value);
  const has = (list, v) => list.some(a => Math.abs(a - v) < 0.001);
  const unbacked = figuresOf(text.replace(ADDRESS, ' ')).filter(f => f.marked || f.value > 10)
    .filter(f => !has(allowed, f.value) && !(!f.marked && has(own, f.value))).map(f => f.value);
  // An unknown address is reported with the figures, so every bot that blocks an unbacked figure blocks it too.
  return { ok: bad.length === 0 && unbacked.length === 0 && unknownAddresses.length === 0, goodQuotes: good, badQuotes: bad, unbackedFigures: unbacked.concat(unknownAddresses) };
}
// A request for the model that must come back as JSON in a fixed shape.
function modelRequest(system, contextBlocks, messages, schemaName, properties) {
  const props = Object.assign({
    language: { type: 'string', description: 'Language of the customer\'s latest message, as a two-letter code such as en or fr' },
    reply: { type: 'string', description: 'What to say to the customer, in their language' },
  }, properties);
  return {
    model: '%MODEL%',
    temperature: 0.2,
    max_tokens: 900,          // a cap on the answer: a cut-off answer is unreadable JSON, which ends in the safe fallback
    response_format: { type: 'json_schema', json_schema: { name: schemaName, strict: true,
      schema: { type: 'object', properties: props, required: Object.keys(props), additionalProperties: false } } },
    messages: [{ role: 'system', content: system }]
      .concat((contextBlocks || []).filter(Boolean).map(c => ({ role: 'system', content: c })))
      .concat(messages),
  };
}

// What the bot says around a handoff, in English and French.
function handoffText(fr, kind, contact) {
  const promise = "%REPLY_TIME%";
  const promiseFr = "%REPLY_TIME_FR%";
  if (kind === 'ask') return fr
    ? "Je peux demander à une personne de l'équipe de vous répondre. Quelle est la meilleure adresse courriel (ou le meilleur numéro) pour vous joindre ?"
    : "I can have a member of the team get back to you. What's the best email (or phone number) to reach you?";
  if (kind === 'done') return fr
    ? "Merci. J'ai transmis notre conversation à l'équipe, et une personne vous répondra à " + contact + ' ' + promiseFr + '.'
    : "Thanks. I've passed our conversation to the team, and a person will get back to you at " + contact + ' ' + promise + '.';
  if (kind === 'again') return fr
    ? "Une personne de l'équipe s'occupe de cette conversation et vous répondra" + (contact ? ' à ' + contact : '') + ". J'ai ajouté votre message pour elle."
    : "A member of the team has this conversation and will reply" + (contact ? ' at ' + contact : '') + ". I've added your message for them.";
  if (kind === 'already') return fr
    ? "L'équipe a déjà votre demande et vous répondra" + (contact ? ' à ' + contact : '') + '.'
    : "The team already has your request and will reply" + (contact ? ' at ' + contact : '') + '.';
  if (kind === 'unsure') return fr
    ? "Je ne veux pas vous donner une information inexacte, alors je préfère demander à l'équipe de confirmer. Quelle est la meilleure adresse courriel pour vous répondre ?"
    : "I don't want to give you a wrong answer, so I'd rather have the team confirm this. What's the best email to send the answer to?";
  if (kind === 'unsure_known') return fr
    ? "Je ne veux pas vous donner une information inexacte, alors j'ai demandé à l'équipe de confirmer. Une personne vous répondra à " + contact + ' ' + promiseFr + '.'
    : "I don't want to give you a wrong answer, so I've asked the team to confirm. A person will get back to you at " + contact + ' ' + promise + '.';
  return '';
}

// What a chat is marked as once the team has it. Where the team answers in the same thread (WhatsApp, Instagram)
// the bot then stays quiet for 12 hours. On a website chat the team answers by email, so the bot keeps answering.
function afterHandoff() { return %STAFF_IN_CHAT% ? 'with a person' : 'bot'; }

// The team is told once about the same thing in a chat, not again on every message.
function tellTeam(state, reason) {
  const key = String(reason || '').slice(0, 200);
  const told = Array.isArray(state.told) ? state.told : (state.told ? [state.told] : []);
  if (told.includes(key)) return 'none';
  state.told = told.concat(key).slice(-10);
  return 'handoff';
}
// Passes the chat to the team when the bot knows how to reach the customer.
function passOn(state, fr, reason, kind) {
  const action = tellTeam(state, reason);
  return { reply: handoffText(fr, action === 'handoff' ? kind : 'already', state.contact), action, status: afterHandoff(), handoff_reason: reason };
}
// Asks how to reach the customer. The question stands for their next two messages, then lapses: an email typed
// much later, about something else, is not its answer.
function askContact(state, fr, reason, kind) {
  state.awaiting_contact = reason;
  state.awaiting_left = 2;
  return { reply: handoffText(fr, kind), action: 'none', status: 'bot', handoff_reason: reason };
}

// The outcomes that are decided without any AI. Returns null when the model should answer.
// It may change `state` (what the bot remembers about this chat). `gaveContact` is what keepContact() returned;
// left out, any email or phone number in the message counts.
function fixedOutcome(msg, chat, state, fr, gaveContact) {
  const gave = gaveContact === undefined ? !!(msg.email || msg.phone) : !!gaveContact;
  if (chat.withPerson) {
    const reason = 'The customer wrote again in a chat that is with a person';
    return { reply: handoffText(fr, 'again', state.contact), action: tellTeam(state, reason), status: 'with a person', handoff_reason: reason, why: 'chat is with a person' };
  }
  if (!msg.user_text) {
    return { reply: fr ? "Je n'ai rien reçu. Pouvez-vous écrire votre question ?" : "I didn't catch that. Could you type your question?", action: 'none', why: 'empty message' };
  }
  if (state.awaiting_contact && state.contact && gave) {
    const reason = state.awaiting_contact;
    state.awaiting_contact = '';
    tellTeam(state, reason);          // remembered, so the same request is not sent again later
    return { reply: handoffText(fr, 'done', state.contact), action: 'handoff', status: afterHandoff(), handoff_reason: reason, why: 'contact received' };
  }
  if (state.awaiting_contact) {
    state.awaiting_left = (state.awaiting_left || 1) - 1;
    if (state.awaiting_left <= 0) state.awaiting_contact = '';
  }
  if (chat.count >= 40) {
    const reason = 'Very long chat (40 messages in a day): a person should take it from here';
    const long = fr ? 'Cette conversation est devenue longue. ' : 'This chat has become long. ';
    const o = state.contact ? passOn(state, fr, reason, 'done') : askContact(state, fr, reason, 'ask');
    return Object.assign(o, { reply: long + o.reply, why: 'turn limit' });
  }
  if (msg.wants_person) {
    const reason = 'The customer asked for a person';
    return Object.assign(state.contact ? passOn(state, fr, reason, 'done') : askContact(state, fr, reason, 'ask'),
      { why: state.contact ? 'asked for a person' : 'asked for a person, no contact yet' });
  }
  return null;
}

// Hand over, or ask for contact details first if the bot has none. Used after the model's answer was checked.
// kind: 'unsure' (or true) when the bot could not back its own answer; 'person' when the customer needs a
// person now (upset, a safety matter): the team is then told at once, even before the bot knows how to reach them.
function handOver(state, fr, reason, kind) {
  const unsure = kind === true || kind === 'unsure';
  if (state.contact) return passOn(state, fr, reason, unsure ? 'unsure_known' : 'done');
  const o = askContact(state, fr, reason, unsure ? 'unsure' : 'ask');
  if (kind === 'person') o.action = tellTeam(state, reason);
  return o;
}
// The language to answer in: French if the message reads as French; a very short message ("ok", a phone
// number, an order number) keeps the language the chat was already in.
function pickLang(text, previous) {
  if (looksFrench(text)) return 'fr';
  const words = norm(text).split(' ').filter(w => /^[a-z']{2,}$/.test(w));
  if (previous === 'fr' && words.length < 3) return 'fr';
  return 'en';
}
