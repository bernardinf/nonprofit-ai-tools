// Deletes data tables on the LOCAL test n8n, so the set-up workflow recreates them with new columns.
//   node tools/local-drop-tables.mjs sc_orders sc_returns      those tables
// Use it after changing a table's columns in a bot.py (a table that exists is never altered by set-up).
import { api } from './n8n.mjs';
const names = process.argv.slice(2);
if (!names.length) { console.log('name the tables to delete'); process.exit(1); }
const project = (await api('GET', '/rest/projects/personal')).id;
const t = await api('GET', `/rest/projects/${project}/data-tables?take=100`);
for (const x of (t.data || t)) {
  if (!names.includes(x.name)) continue;
  await api('DELETE', `/rest/projects/${project}/data-tables/${x.id}`);
  console.log('deleted', x.name);
}
