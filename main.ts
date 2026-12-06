// Entry program for make.fun news-image-20261206.
//
// The frontpage image is rendered ahead of time by tools/make_image.py
// (Pillow, deterministic, no network) and committed as entry.png next to
// this file. This program's only job is to deliver that finished image:
// copy entry.png into the harness output directory ($MAKEFUN_OUTPUT_DIR,
// default /output), after checking the file exists, starts with the PNG
// magic bytes, and is non-empty. Runs under Node 22.

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const src = join(here, "entry.png");
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error("entry.png is missing next to main.ts");
}

const magic = readFileSync(src).subarray(0, 8);
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const looksLikePng = PNG_MAGIC.every((byte, i) => magic[i] === byte);
if (!looksLikePng) {
  throw new Error("entry.png does not start with the PNG signature");
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);

const delivered = statSync(dst).size;
if (delivered === 0) {
  throw new Error("delivered entry.png is empty");
}
console.log(`entry.png delivered to ${dst} (${delivered} bytes)`);
