// Helpers for the local tests. A test scripts what the "model" will say, sends the bot a message the way a
// customer would, then checks the reply, what was saved, and what the model was shown.
import { createHash } from 'node:crypto';
import { api, BASE } from './n8n.mjs';

const MOCK = 'http://127.0.0.1:5692';
export const run = Date.now().toString(36);          // makes every test run use fresh chat ids
let passed = 0, failed = 0;
const failures = [];

// The same stable ids the Python kit gives webhooks.
export function uid(...parts) {
  const ns = Buffer.from('6ba7b8119dad11d180b400c04fd430c8', 'hex');
  const h = createHash('sha1').update(Buffer.concat([ns, Buffer.from('support-chatbots/' + parts.join('/'))])).digest();
  h[6] = (h[6] & 0x0f) | 0x50; h[8] = (h[8] & 0x3f) | 0x80;
  const x = h.subarray(0, 16).toString('hex');
  return `${x.slice(0, 8)}-${x.slice(8, 12)}-${x.slice(12, 16)}-${x.slice(16, 20)}-${x.slice(20)}`;
}

const j = async (url, body) => (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body || {}) })).json();
// The stand-in model keeps one lane per bot (the two digits its folder starts with). Call useBot('05-orders') first.
let ns = 'default';
export const useBot = key => { ns = key.slice(0, 2); };
export const reset = () => j(`${MOCK}/${ns}/__reset`);
// What the model will answer next, in order. Each is an object (sent as JSON), { tool_calls: [...] } or { error: 500 }.
export const model = (...answers) => j(`${MOCK}/${ns}/__script`, { responses: answers.map(a => (a && (a.tool_calls || a.error || a.content !== undefined)) ? a : { content: a }) });
export const modelSaw = async () => (await (await fetch(`${MOCK}/${ns}/__requests`)).json()).requests;
export const lastPrompt = async () => { const r = await modelSaw(); return r.length ? JSON.stringify(r[r.length - 1].messages) : ''; };

// One message through n8n's website chat, exactly as the chat window sends it.
export async function chat(key, session, text) {
  const r = await fetch(`${BASE}/webhook/${uid(key, 'chat')}/chat`, { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ action: 'sendMessage', sessionId: session + '-' + run, chatInput: text }) });
  const body = await r.json().catch(() => ({}));
  return body.output !== undefined ? String(body.output) : 'HTTP ' + r.status + ' ' + JSON.stringify(body);
}
// A raw call to one of the bots' webhooks (WhatsApp, the phone platform, the app, a form).
export async function hook(pathname, body, headers = {}, method = 'POST') {
  const r = await fetch(`${BASE}/webhook/${pathname}`, { method, headers: Object.assign({ 'content-type': 'application/json' }, headers), body: method === 'GET' ? undefined : JSON.stringify(body) });
  const text = await r.text();
  let json; try { json = JSON.parse(text); } catch { json = text; }
  return { status: r.status, body: json };
}

let project = null, tables = null;
export async function rows(table, where = () => true) {
  if (!project) project = (await api('GET', '/rest/projects/personal')).id;
  if (!tables) { const t = await api('GET', `/rest/projects/${project}/data-tables?take=100`); tables = Object.fromEntries((t.data || t).map(x => [x.name, x.id])); }
  // Read in id order and keep each row once, so rows added by another test while this runs cannot shift the pages.
  const byId = new Map();
  for (let skip = 0; ; skip += 100) {
    const r = await api('GET', `/rest/projects/${project}/data-tables/${tables[table]}/rows?take=100&skip=${skip}&sortBy=id:asc`);
    for (const row of r.data) byId.set(row.id, row);
    if (skip + r.data.length >= r.count || !r.data.length) break;
  }
  return [...byId.values()].filter(where);
}
export const mine = session => r => r.session_id === session + '-' + run;

export function check(name, ok, info) {
  if (ok) { passed++; console.log('  ok   ' + name); }
  else { failed++; failures.push(name); console.log('  FAIL ' + name + (info !== undefined ? '\n         ' + String(typeof info === 'string' ? info : JSON.stringify(info)).slice(0, 600) : '')); }
}
export const has = (text, ...parts) => parts.every(p => String(text).toLowerCase().includes(String(p).toLowerCase()));
export function title(t) { console.log('\n' + t); }
export function summary() { console.log(`\n${passed} passed, ${failed} failed` + (failed ? ': ' + failures.join(' | ') : '')); return failed; }
export const wait = ms => new Promise(r => setTimeout(r, ms));
