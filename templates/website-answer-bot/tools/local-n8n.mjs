// Starts a private n8n on this computer for testing the bots, on http://127.0.0.1:5690.
// It keeps its data in build/.local-n8n and never touches the live n8n.
import { spawn } from 'node:child_process';
import { existsSync, readdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import os from 'node:os';
import path from 'node:path';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const env = {
  ...process.env,
  N8N_USER_FOLDER: path.join(root, '.local-n8n'),
  N8N_PORT: '5690',
  N8N_LISTEN_ADDRESS: '127.0.0.1',
  WEBHOOK_URL: 'http://127.0.0.1:5690/',
  N8N_SECURE_COOKIE: 'false',
  N8N_DIAGNOSTICS_ENABLED: 'false',
  N8N_VERSION_NOTIFICATIONS_ENABLED: 'false',
  N8N_TEMPLATES_ENABLED: 'false',
  N8N_PERSONALIZATION_ENABLED: 'false',
  N8N_HIRING_BANNER_ENABLED: 'false',
  GENERIC_TIMEZONE: 'America/Toronto',
  N8N_LOG_LEVEL: 'info',
  N8N_RUNNERS_BROKER_PORT: '5691',
};

// Use the n8n already downloaded by npx if there is one (no download, same version every time).
const cache = path.join(os.homedir(), 'AppData', 'Local', 'npm-cache', '_npx');
let bin = null;
if (existsSync(cache)) {
  for (const d of readdirSync(cache)) {
    const candidate = path.join(cache, d, 'node_modules', 'n8n', 'bin', 'n8n');
    if (existsSync(candidate)) { bin = candidate; break; }
  }
}
const child = bin
  ? spawn(process.execPath, [bin, 'start'], { env, stdio: 'inherit' })
  : spawn('npx', ['--yes', 'n8n', 'start'], { env, stdio: 'inherit', shell: true });
child.on('exit', code => process.exit(code ?? 0));
for (const s of ['SIGINT', 'SIGTERM']) process.on(s, () => child.kill());
