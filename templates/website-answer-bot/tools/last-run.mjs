// Shows what happened in the latest run of a workflow on the local n8n: each step, how many items, any error.
//   node tools/last-run.mjs "01"            latest run of the workflow whose name starts with 01
//   node tools/last-run.mjs "01" "Step"     also prints that step's first output item
import { createRequire } from 'node:module';
import { readdirSync, existsSync } from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { api } from './n8n.mjs';

const cache = path.join(os.homedir(), 'AppData', 'Local', 'npm-cache', '_npx');
let flatted = null;
for (const d of readdirSync(cache)) {
  const p = path.join(cache, d, 'node_modules', 'flatted');
  if (existsSync(p)) { flatted = createRequire(import.meta.url)(p); break; }
}
const [prefix, showNode] = process.argv.slice(2);
const list = await api('GET', '/rest/workflows?take=250');
const wf = (list.data || list).find(w => w.name.startsWith(prefix));
if (!wf) { console.log('no workflow starts with', prefix); process.exit(1); }
const ex = await api('GET', '/rest/executions?filter=' + encodeURIComponent(JSON.stringify({ workflowId: wf.id })) + '&limit=1');
const first = (ex.results || ex.data || ex)[0];
if (!first) { console.log('no runs yet for', wf.name); process.exit(0); }
const full = await api('GET', '/rest/executions/' + first.id);
const data = typeof full.data === 'string' ? flatted.parse(full.data) : full.data;
console.log(wf.name, '| run', first.id, '|', full.status, '|', full.mode);
const runData = data.resultData.runData || {};
const rows = Object.entries(runData).map(([name, runs]) => ({ name, run: runs[0] })).sort((a, b) => a.run.startTime - b.run.startTime);
for (const { name, run } of rows) {
  const outs = (run.data && run.data.main || []).map(o => (o ? o.length : 0)).join('/');
  const err = run.error ? '  ERROR: ' + (run.error.message || '') + (run.error.description ? ' | ' + run.error.description : '') : '';
  const soft = !run.error && run.data && run.data.main && run.data.main[0] && run.data.main[0][0] && run.data.main[0][0].json && run.data.main[0][0].json.error ? '  (soft error: ' + JSON.stringify(run.data.main[0][0].json.error).slice(0, 200) + ')' : '';
  console.log(' ', String(run.executionTime).padStart(5) + 'ms', name.padEnd(38), 'items ' + outs + err + soft);
  if (showNode && name === showNode) console.log(JSON.stringify(run.data.main.map(o => o && o[0] && o[0].json), null, 1).slice(0, 4000));
}
if (data.resultData.error) console.log('RUN ERROR:', data.resultData.error.message, '|', data.resultData.error.description || '', '| at', data.resultData.lastNodeExecuted);
