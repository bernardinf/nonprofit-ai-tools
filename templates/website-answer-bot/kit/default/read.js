// What arrives from the website chat is { sessionId, chatInput }. This turns it into the shape every
// later step uses, and runs the checks that must never depend on the AI.
const inp = $input.first().json;
let text = String(inp.chatInput || '').trim();
const tooLong = text.length > 1200;          // a very long message is cut, not refused
if (tooLong) text = text.slice(0, 1200);

return [{ json: {
  bot: '%BOT%',
  channel: 'web',
  // A caller that sends no session id gets a chat of its own with no memory, never one shared with other callers.
  session_id: String(inp.sessionId || 'anon-' + Date.now() + '-' + Math.random().toString(36).slice(2)),
  user_text: text,
  too_long: tooLong,
  wants_person: wantsPerson(text),            // "can I talk to a person", in English or French
  email: findEmail(text),
  phone: findPhone(text),
} }];
