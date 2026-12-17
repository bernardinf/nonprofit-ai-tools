// Runs the local tests:  node tools/test.mjs        all bots
//                        node tools/test.mjs 01 05  only those
// Needs the local n8n (preview "support-chatbots-local-n8n") and the stand-in model (node tools/mock-llm.mjs).
// Each bot's tests run in their own process, so every bot gets its own chat ids and they cannot mix
// in the shared tables.
import { readdirSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { root } from './n8n.mjs';
import { summary } from './testlib.mjs';

const args = process.argv.slice(2);
if (args[0] === '--one') {
  // One bot, in this process.
  const file = path.join(root, 'bots', args[1], 'test.mjs');
  try { await (await import(pathToFileURL(file).href)).default(); }
  catch (e) { console.log('  FAIL ' + args[1] + ' crashed: ' + e.message); console.log('\n0 passed, 1 failed: ' + args[1] + ' crashed'); process.exit(1); }
  process.exit(summary() ? 1 : 0);
}

let passed = 0, failed = 0;
const failures = [];
for (const d of readdirSync(path.join(root, 'bots')).sort()) {
  if (args.length && !args.some(p => d.startsWith(p))) continue;
  if (!existsSync(path.join(root, 'bots', d, 'test.mjs'))) continue;
  const r = spawnSync(process.execPath, [fileURLToPath(import.meta.url), '--one', d], { encoding: 'utf8', maxBuffer: 20 * 1024 * 1024 });
  const lines = (r.stdout || '').trimEnd().split('\n');
  const m = (lines[lines.length - 1] || '').match(/^(\d+) passed, (\d+) failed(?:: (.*))?$/);
  if (m) { lines.pop(); passed += Number(m[1]); failed += Number(m[2]); if (m[3]) failures.push(...m[3].split(' | ').map(f => d.slice(0, 2) + ' ' + f)); }
  else { failed++; failures.push(d + ' gave no result'); }
  console.log(lines.join('\n').trimEnd() + (r.stderr ? '\n' + r.stderr.trim() : ''));
}
console.log(`\n${passed} passed, ${failed} failed` + (failed ? ': ' + failures.join(' | ') : ''));
if (failed) process.exitCode = 1;
