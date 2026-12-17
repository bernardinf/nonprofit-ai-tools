// Every path that answers the customer comes through here, so what is sent and what is saved always match.
const msg = $('Read the message').first().json;
const d = $('Check the answer and decide').first().json;

return [{ json: {
  session_id: msg.session_id,
  channel: msg.channel,
  user_text: msg.user_text,
  reply: d.reply,
  status: d.status || 'bot',
  action: d.action || 'none',
  language: d.language || 'en',
  state: d.state || {},
  detail: d.detail || {},
} }];
