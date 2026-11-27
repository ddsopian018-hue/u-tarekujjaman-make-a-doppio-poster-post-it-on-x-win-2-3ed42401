// Doppio poster entry for make.fun (Node 22, standard library only).
//
// The entry is the X post itself: the poster (doppio-poster.png) is posted
// on X from a public account with the caption the bounty rules ask for,
// and POST.json at this repository's root names that post. This program
// only copies POST.json from the repository into the output directory,
// where the gate reads it. Nothing this program writes is scored — the
// house reads the post's likes, reposts and quotes from X itself.
//
// Local check, exactly as the grader runs it (two runs must write the
// same bytes, so this program does no I/O besides the single copy):
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';

// The grader mounts the repository at /bot and the output at /output;
// outside the grader's container the two env vars stand in for them.
const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

mkdirSync(OUTPUT_DIR, { recursive: true });

try {
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
} catch (err) {
  console.error(
    `could not copy POST.json from ${BOT_DIR}: ${(err as Error).message}`,
  );
  process.exit(1);
}
