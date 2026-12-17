// A stand-in for the OpenAI API, for testing the bots on this computer without spending anything.
// It listens on http://127.0.0.1:5692/v1 and answers the two calls the bots make:
//   POST /v1/chat/completions   the model's reply
//   POST /v1/embeddings         text turned into numbers for search
// Tests tell it what the "model" should say next (POST /__script) and read back what it was sent
// (GET /__requests), so a test can prove both what the bot does with an answer and what the model was shown.
import http from 'node:http';
import { createHash } from 'node:crypto';

const PORT = Number(process.env.MOCK_LLM_PORT || 5692);
// Each bot talks to its own address (/05/v1/...), so tests of different bots can run at the same time.
const spaces = {};
const space = ns => (spaces[ns] = spaces[ns] || { queue: [], requests: [] });

const read = req => new Promise(resolve => { let s = ''; req.on('data', d => (s += d)); req.on('end', () => resolve(s)); });
const send = (res, code, obj) => { res.writeHead(code, { 'content-type': 'application/json' }); res.end(JSON.stringify(obj)); };

// With no script, build an answer that fits the JSON schema the bot asked for, echoing the last user message.
function fromSchema(schema, lastUser) {
  if (!schema) return null;
  const make = (s, key) => {
    if (s.enum) return s.enum[0];
    const t = Array.isArray(s.type) ? s.type[0] : s.type;
    if (t === 'object') { const o = {}; for (const [k, v] of Object.entries(s.properties || {})) o[k] = make(v, k); return o; }
    if (t === 'array') return [];
    if (t === 'boolean') return false;
    if (t === 'number' || t === 'integer') return 0;
    if (key === 'reply') return '(test model) You said: ' + lastUser;
    return '';
  };
  return make(schema, '');
}

// A crude but stable embedding: each word lands in one of 256 slots. Texts that share words score as similar.
function embed(text) {
  const v = new Array(256).fill(0);
  for (const w of String(text).toLowerCase().normalize('NFD').replace(/[^a-z0-9 ]/g, ' ').split(/\s+/).filter(x => x.length > 2)) {
    v[createHash('md5').update(w).digest()[0]] += 1;
  }
  const n = Math.sqrt(v.reduce((a, b) => a + b * b, 0)) || 1;
  return v.map(x => x / n);
}

const server = http.createServer(async (req, res) => {
  let url = req.url.split('?')[0];
  let ns = 'default';
  const m = url.match(/^\/([A-Za-z0-9_-]+)(\/(?:v1\/|__).*)$/);
  if (m && m[1] !== 'v1') { ns = m[1]; url = m[2]; }
  const sp = space(ns);
  const raw = await read(req);
  let body = {}; try { body = raw ? JSON.parse(raw) : {}; } catch { /* leave empty */ }

  if (url === '/__script') { sp.queue.push(...(body.responses || [])); return send(res, 200, { queued: sp.queue.length }); }
  if (url === '/__reset') { sp.queue = []; sp.requests = []; return send(res, 200, { ok: true }); }
  if (url === '/__requests') return send(res, 200, { requests: sp.requests });
  if (url === '/v1/models') return send(res, 200, { object: 'list', data: [{ id: 'gpt-4.1-mini', object: 'model' }, { id: 'text-embedding-3-small', object: 'model' }] });

  if (url === '/v1/embeddings') {
    const inputs = Array.isArray(body.input) ? body.input : [body.input];
    return send(res, 200, { object: 'list', model: body.model, data: inputs.map((t, i) => ({ object: 'embedding', index: i, embedding: embed(t) })), usage: { prompt_tokens: 1, total_tokens: 1 } });
  }

  if (url === '/v1/chat/completions') {
    sp.requests.push(body);
    const messages = body.messages || [];
    const lastUser = [...messages].reverse().find(m => m.role === 'user');
    const lastUserText = lastUser ? (typeof lastUser.content === 'string' ? lastUser.content : JSON.stringify(lastUser.content)) : '';
    const afterTool = messages.length && messages[messages.length - 1].role === 'tool';
    let next = sp.queue.shift();
    let message;
    if (next && next.error) return send(res, next.error, { error: { message: 'scripted failure', type: 'server_error' } });
    if (next && next.tool_calls) {
      message = { role: 'assistant', content: null, tool_calls: next.tool_calls.map((t, i) => ({ id: 'call_' + Date.now() + '_' + i, type: 'function', function: { name: t.name, arguments: JSON.stringify(t.arguments || {}) } })) };
    } else if (next) {
      message = { role: 'assistant', content: typeof next.content === 'string' ? next.content : JSON.stringify(next.content) };
    } else {
      const schema = body.response_format && body.response_format.json_schema && body.response_format.json_schema.schema;
      const obj = fromSchema(schema, lastUserText);
      message = { role: 'assistant', content: obj ? JSON.stringify(obj) : (afterTool ? '(test model) Done, using what the tool returned.' : '(test model) You said: ' + lastUserText) };
    }
    return send(res, 200, {
      id: 'chatcmpl-mock', object: 'chat.completion', created: Math.floor(Date.now() / 1000), model: body.model || 'mock',
      choices: [{ index: 0, message, finish_reason: message.tool_calls ? 'tool_calls' : 'stop' }],
      usage: { prompt_tokens: 100, completion_tokens: 20, total_tokens: 120, prompt_tokens_details: { cached_tokens: 0 } },
    });
  }
  send(res, 404, { error: { message: 'not mocked: ' + url } });
});
server.listen(PORT, '127.0.0.1', () => console.log('mock model on http://127.0.0.1:' + PORT + '/v1'));
