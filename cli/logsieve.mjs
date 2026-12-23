#!/usr/bin/env node
import { readFileSync } from 'node:fs';
import { inspect } from './files.mjs';
import { pack } from './pack.mjs';

const args = process.argv.slice(2);
if (args.length > 1 || args[0] === '--help') {
  console.error('Usage: logsieve [file|-]');
  process.exitCode = args.length > 1 ? 2 : 0;
} else {
  try {
    const source = !args.length || args[0] === '-' ? 0 : args[0];
    const raw = readFileSync(source, 'utf8');
    process.stdout.write(pack(inspect(raw)));
  } catch (error) {
    console.error('logsieve v4:', error.message);
    process.exitCode = 1;
  }
}
