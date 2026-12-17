// Puts the workflows in dist/ on the private local n8n and switches them on.
//   node tools/deploy-local.mjs          all of them
//   node tools/deploy-local.mjs 01 00    only those whose file name starts with 01 or 00
// The model calls are pointed at the stand-in model (tools/mock-llm.mjs), so nothing is spent.
import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { api, root } from './n8n.mjs';

const MOCK = 'http://127.0.0.1:5692';   // each bot gets its own address on the stand-in model: /NN/v1
const only = process.argv.slice(2);
const files = readdirSync(path.join(root, 'dist')).filter(f => f.endsWith('.json') && (!only.length || only.some(p => f.startsWith(p)))).sort();

// One credential per bot for the stand-in model, so each bot's model calls land in its own lane.
const creds = await api('GET', '/rest/credentials');
async function modelCred(ns) {
  const name = 'Stand-in model ' + ns;
  let c = creds.find(x => x.type === 'openAiApi' && x.name === name);
  if (!c) { c = await api('POST', '/rest/credentials', { name, type: 'openAiApi', data: { apiKey: 'local-test', url: `${MOCK}/${ns}/v1` } }); creds.push(c); }
  return c;
}

const existing = await api('GET', '/rest/workflows?take=250');
const list = existing.data || existing;
const byName = Object.fromEntries(list.map(w => [w.name, w]));

// Tool workflows are referred to by name in dist (@@WF:name@@) and by id on a server: deploy in file order,
// and fill each id in once the workflow it points to exists.
const ids = Object.fromEntries(list.map(w => [w.name, w.id]));

for (const file of files) {
  const ns = file.slice(0, 2);
  const openai = await modelCred(ns);
  let text = readFileSync(path.join(root, 'dist', file), 'utf8').split('https://api.openai.com/v1').join(`${MOCK}/${ns}/v1`);
  text = text.replace(/@@WF:([^@]+)@@/g, (m, name) => { if (!ids[name]) throw new Error(file + ' needs the workflow "' + name + '" first'); return ids[name]; });
  const wf = JSON.parse(text);
  for (const n of wf.nodes) {
    // A sending step with no saved account (no n8n-credentials.json) is switched off locally too.
    if (!n.credentials) {
      if ((n.parameters || {}).nodeCredentialType === 'openAiApi' || /lmChatOpenAi$/.test(n.type)) n.credentials = { openAiApi: { id: openai.id, name: openai.name } };
      else if (/\.(gmail|telegram|telegramTrigger)$/.test(n.type)) n.disabled = true;
      continue;
    }
    if (n.credentials.openAiApi) n.credentials = { openAiApi: { id: openai.id, name: openai.name } };
    else { delete n.credentials; n.disabled = true; }   // Gmail and the like are not connected locally: the step is switched off and passes data through
  }
  let saved;
  if (byName[wf.name]) {
    const cur = await api('GET', '/rest/workflows/' + byName[wf.name].id);
    if (cur.active) await api('POST', `/rest/workflows/${cur.id}/deactivate`).catch(() => {});
    const fresh = await api('GET', '/rest/workflows/' + cur.id);
    saved = await api('PATCH', '/rest/workflows/' + cur.id, { name: wf.name, nodes: wf.nodes, connections: wf.connections, settings: wf.settings, versionId: fresh.versionId });
  } else {
    saved = await api('POST', '/rest/workflows', wf);
  }
  ids[wf.name] = saved.id;
  // A workflow that another workflow calls must be published too, or the caller cannot be.
  const hasTrigger = wf.nodes.some(n => /trigger|webhook/i.test(n.type) && !/manualTrigger/.test(n.type));
  let state = 'saved';
  if (hasTrigger) {
    const r = await api('POST', `/rest/workflows/${saved.id}/activate`, { versionId: saved.versionId });
    state = r.active ? 'on' : 'NOT on';
  }
  console.log(state.padEnd(6), saved.id, wf.name);
}
