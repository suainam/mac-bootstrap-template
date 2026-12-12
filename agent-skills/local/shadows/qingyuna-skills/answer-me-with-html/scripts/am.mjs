#!/usr/bin/env node
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const cli = new URL('../../../../../external/quarantine/qingyuna-skills/answer-me-with-html/scripts/am.mjs', import.meta.url);
const digest = createHash('sha256').update(readFileSync(cli)).digest('hex');
if (digest !== '5e6f5cefa95f454a3261bc0cf20c40d2ae606f99a2cb24433fd36cdbb637076e') {
  throw new Error('Review the updated upstream CLI before refreshing the local shadow.');
}
process.argv[1] = fileURLToPath(cli);
await import(cli.href);
