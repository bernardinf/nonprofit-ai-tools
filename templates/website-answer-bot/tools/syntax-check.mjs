// Checks that every Code node in dist/ is valid JavaScript, before anything is deployed.
import { readdirSync, readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const dist = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'dist');
let bad = 0, count = 0;
for (const f of readdirSync(dist).filter(f => f.endsWith('.json'))) {
  const wf = JSON.parse(readFileSync(path.join(dist, f), 'utf8'));
  const walk = (nodes) => { for (const n of nodes) {
    const src = n.parameters && (n.parameters.jsCode);
    if (src) { count++; try { new Function('$input', '$', 'DateTime', '$json', '$now', 'items', '"use strict"; return (async () => {' + src + '\n})'); } catch (e) { bad++; console.log('SYNTAX', f, '|', n.name, '|', e.message); } }
  } };
  walk(wf.nodes);
}
console.log(bad ? bad + ' Code nodes with errors' : count + ' Code nodes parse');
process.exit(bad ? 1 : 0);
