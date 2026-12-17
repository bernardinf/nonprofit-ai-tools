// One-time setup of the private local n8n: creates its owner account (kept in .local-n8n/owner.json,
// used only on this computer) and prints what the REST API looks like.
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { randomBytes } from 'node:crypto';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const file = path.join(root, '.local-n8n', 'owner.json');
const BASE = 'http://127.0.0.1:5690';
let owner = existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : null;
if (!owner) {
  owner = { email: 'local-test@example.com', firstName: 'Local', lastName: 'Test', password: 'Lt-' + randomBytes(9).toString('base64url') + '9a' };
  const r = await fetch(BASE + '/rest/owner/setup', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(owner) });
  console.log('owner setup', r.status);
  if (!r.ok) { console.log((await r.text()).slice(0, 300)); process.exit(1); }
  writeFileSync(file, JSON.stringify(owner, null, 2));
}
const r = await fetch(BASE + '/rest/login', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ emailOrLdapLoginId: owner.email, password: owner.password }) });
console.log('login', r.status, (r.headers.get('set-cookie') || '').split(';')[0].slice(0, 12) + '…');
