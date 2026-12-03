// Entry point for the news-image-20261203 submission.
//
// Copies the pre-rendered entry.png that sits next to this file into the
// output directory, then validates the copy: it must be a real PNG, exactly
// 1024 x 1024 pixels, and at most 1 MiB. Any failure exits non-zero.
// Node 22, standard library only. No network, no randomness.

import { copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const MAX_BYTES = 1024 * 1024;
const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

function fail(message: string): never {
  console.error(`error: ${message}`);
  process.exit(1);
}

let data: Buffer;
try {
  data = readFileSync(source);
} catch {
  fail(`cannot read ${source} — entry.png must sit next to main.ts`);
}

if (data.length > MAX_BYTES) {
  fail(`entry.png is ${data.length} bytes, over the 1 MiB limit`);
}

if (data.length < 24) {
  fail(`entry.png is only ${data.length} bytes — too short to be a PNG`);
}

if (!data.subarray(0, 8).equals(PNG_SIGNATURE)) {
  fail("entry.png does not start with the PNG signature");
}

if (data.subarray(12, 16).toString("ascii") !== "IHDR") {
  fail("entry.png has no IHDR chunk where one is expected");
}

// PNG header layout: 8-byte signature, then the IHDR chunk. Width is the
// first 4 bytes of the IHDR data (offset 16), height the next 4 (offset 20),
// both big-endian.
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const copied = readFileSync(target);
if (!copied.equals(data)) {
  fail("copied file differs from entry.png");
}

console.log(`wrote ${target} (${copied.length} bytes, ${width}x${height})`);
