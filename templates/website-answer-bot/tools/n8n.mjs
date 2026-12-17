// Small client for the private local n8n's REST API (the same calls the editor makes).
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
export const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
export const BASE = process.env.N8N_BASE || 'http://127.0.0.1:5690';
let cookie = null;
export async function login() {
  const owner = JSON.parse(readFileSync(path.join(root, '.local-n8n', 'owner.json'), 'utf8'));
  const r = await fetch(BASE + '/rest/login', { method: 'POST', headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ emailOrLdapLoginId: owner.email, password: owner.password }) });
  if (!r.ok) throw new Error('login ' + r.status);
  cookie = r.headers.get('set-cookie').split(';')[0];
}
export async function api(method, url, body) {
  if (!cookie) await login();
  const r = await fetch(BASE + url, { method, headers: { 'content-type': 'application/json', cookie, 'browser-id': 'local-test' },
    body: body === undefined ? undefined : JSON.stringify(body) });
  const text = await r.text();
  let json; try { json = JSON.parse(text); } catch { json = text; }
  if (!r.ok) throw Object.assign(new Error(method + ' ' + url + ' -> ' + r.status + ' ' + text.slice(0, 400)), { status: r.status });
  return json && json.data !== undefined ? json.data : json;
}
