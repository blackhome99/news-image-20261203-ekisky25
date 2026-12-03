// Entry point for the news-image-20261203 submission, version 8.
//
// Copies the pre-rendered entry.png that sits next to this file into the
// output directory, then validates the copy: it must be a real PNG, exactly
// 1024 x 1024 pixels, and at most 1 MiB. Any failure exits non-zero.
// Node 22, standard library only. No network, no randomness.
//
// v8: the inset tab no longer covers Alaska - "EUROPE x1.7" moved inside
// the inset box (bottom-left corner, over open Atlantic, land-free by a
// pixel scan) and the legend drops the redundant "(x1.7)". The coastline
// got a fresh-eyes audit: the probe found Africa's polygon was
// self-intersecting (a bowtie that pinched the continent to a narrow
// strip at the equator), and Borneo, New Guinea and Madagascar were
// missing entirely; all four are retraced/redrawn, so Nairobi now sits at
// its true point on land. The audit also caught the repulsion shoving
// three pins into the sea (Geneva south into the Mediterranean, Brussels
// north into the North Sea, Kyiv north off land) - Geneva & Brussels now
// share one combined "6 / 9" pill (same pattern as Beirut/Ankara's
// "8 / 11"), and all four combined-pill pins are fixed at their true
// points and take no part in the repulsion, so they can no longer shove
// neighbours off land. The render prints a pin audit (every main pin and
// inset marker checked at its final position) and must finish with no
// warnings. Everything else is kept from v7: 44 dated stories across 12
// regions, daylight Kyiv lead scene, 141px map + 240x127 inset, Iberia
// coastline fix, ASIA + AFRICA labels on open ocean, 13 drawn scenes,
// 8-moment timeline, DATE CHECK, KPI 6 numbers, the "8 / 11" and
// "3 / 20" combined pills. Deterministic render. The image is drawn by
// render.py (Python + Pillow, no network); this entry point only copies
// and validates the finished PNG.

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

// A truncated PNG still has a valid IHDR, so also require the IEND chunk
// at the very end: 4 zero length bytes, the ASCII letters IEND, then CRC.
if (data.length < 12 || data.subarray(data.length - 8, data.length - 4).toString("ascii") !== "IEND") {
  fail("entry.png has no IEND chunk at the end — file looks truncated");
}

// PNG header layout: 8-byte signature, then the IHDR chunk. Width is the
// first 4 bytes of the IHDR data (offset 16), height the next 4 (offset 20),
// both big-endian.
const width = data.readUInt32BE(16);
const height = data.readUInt32BE(20);
if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
  fail(`entry.png is ${width}x${height}, expected 1024x1024`);
}

// IHDR data continues: bit depth at offset 24, colour type at offset 25.
// render.py writes plain RGB (colour type 2) at 8 bits per channel, so
// anything else means the file is not our rendered page (e.g. a palette
// or greyscale PNG swapped in by mistake).
const bitDepth = data[24];
const colorType = data[25];
if (bitDepth !== 8 || colorType !== 2) {
  fail(`entry.png is bit depth ${bitDepth}, colour type ${colorType}, expected 8-bit RGB`);
}

// The IHDR chunk carries a CRC32 over its type + data (bytes 12..28,
// stored big-endian at bytes 29..32). A file with a flipped header byte
// can still pass every check above (valid signature, IHDR, dimensions,
// bit depth), so verify the CRC too - a mismatch means the header was
// corrupted or hand-edited after rendering.
const CRC_TABLE: number[] = [];
for (let n = 0; n < 256; n++) {
  let c = n;
  for (let k = 0; k < 8; k++) {
    c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  CRC_TABLE[n] = c >>> 0;
}
function crc32(buf: Buffer): number {
  let c = 0xffffffff;
  for (const b of buf) {
    c = CRC_TABLE[(c ^ b) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}
const ihdrCrc = crc32(data.subarray(12, 29));
const storedCrc = data.readUInt32BE(29);
if (ihdrCrc !== storedCrc) {
  fail(`entry.png IHDR CRC mismatch (computed ${ihdrCrc}, stored ${storedCrc}) — header is corrupt`);
}

// v8: walk the whole chunk chain after IHDR (offset 33) up to IEND. A
// file can carry a valid signature + IHDR + IEND yet hide a truncated or
// corrupted image body, so verify the chain itself: every chunk length
// must fit inside the file, every chunk type must be four printable
// ASCII letters, at least one IDAT chunk must exist (the actual pixel
// data), and every IDAT chunk's CRC32 must match its stored value. The
// walk must land exactly on the IEND chunk at the end of the file.
let offset = 33;
let idatCount = 0;
while (offset < data.length - 12) {
  const length = data.readUInt32BE(offset);
  const type = data.subarray(offset + 4, offset + 8).toString("ascii");
  if (!/^[A-Za-z]{4}$/.test(type)) {
    fail(`entry.png has a chunk with a bad type at offset ${offset} — file is corrupt`);
  }
  const chunkEnd = offset + 12 + length;
  if (chunkEnd > data.length) {
    fail(`entry.png chunk ${type} at offset ${offset} claims ${length} bytes but runs past the end of the file`);
  }
  if (type === "IDAT") {
    idatCount++;
    const computed = crc32(data.subarray(offset + 4, offset + 8 + length));
    const stored = data.readUInt32BE(offset + 8 + length);
    if (computed !== stored) {
      fail(`entry.png IDAT chunk ${idatCount} CRC mismatch (computed ${computed}, stored ${stored}) — image data is corrupt`);
    }
  }
  offset = chunkEnd;
}
if (idatCount === 0) {
  fail("entry.png has no IDAT chunk — it carries no image data");
}
if (offset !== data.length - 12) {
  fail(`entry.png chunk chain ends at offset ${offset}, expected ${data.length - 12} (IEND) — trailing or missing data`);
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);

const copied = readFileSync(target);
if (!copied.equals(data)) {
  fail("copied file differs from entry.png");
}

console.log(`wrote ${target} (${copied.length} bytes, ${width}x${height})`);
