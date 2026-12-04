// main.ts — News Image 20261203 v9 (producer)
// Finds entry.png next to this script (import.meta.url, so it works from any
// working directory), validates it byte-by-byte as a 1024x1024 8-bit RGB PNG,
// and copies it to the harness output directory (MAKEFUN_OUTPUT_DIR, default
// /output) as entry.png. Exits 0 only when the PNG is valid and the copy
// landed byte-identical; exits 1 with a clear message otherwise.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const EXPECTED_WIDTH = 1024;
const EXPECTED_HEIGHT = 1024;
const EXPECTED_BIT_DEPTH = 8;
const EXPECTED_COLOR_TYPE = 2; // truecolour (RGB)

// PNG signature: 89 50 4E 47 0D 0A 1A 0A
const PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

// CRC-32 (IEEE, polynomial 0xEDB88320), table-driven.
const CRC_TABLE: Uint32Array = (() => {
  const table = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) {
      c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    }
    table[n] = c >>> 0;
  }
  return table;
})();

function crc32(buf: Buffer): number {
  let crc = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    crc = CRC_TABLE[(crc ^ buf[i]) & 0xff] ^ (crc >>> 8);
  }
  return (crc ^ 0xffffffff) >>> 0;
}

function fail(message: string): never {
  console.error(`main.ts: FAIL: ${message}`);
  process.exit(1);
}

function main(): void {
  // 1. Locate entry.png next to this script, independent of cwd.
  const scriptDir = dirname(fileURLToPath(import.meta.url));
  const sourcePath = join(scriptDir, "entry.png");

  let png: Buffer;
  try {
    png = readFileSync(sourcePath);
  } catch (err) {
    fail(`cannot read entry.png next to main.ts (${sourcePath}): ${(err as Error).message}`);
  }

  // 2. Validate the PNG byte by byte.
  const minBytes = PNG_SIGNATURE.length + 25 + 12; // signature + IHDR chunk + IEND chunk
  if (png.length < minBytes) {
    fail(`entry.png is too short (${png.length} bytes) to be a PNG`);
  }
  if (!png.subarray(0, 8).equals(PNG_SIGNATURE)) {
    fail("entry.png does not start with the PNG signature");
  }

  // Walk the chunks: length(4 BE) + type(4) + data(length) + CRC(4).
  let offset = 8;
  let seenIhdr = false;
  let seenIdat = false;
  let seenIend = false;
  let idatBytes = 0;
  let width = 0;
  let height = 0;

  while (offset + 8 <= png.length) {
    const length = png.readUInt32BE(offset);
    const type = png.toString("ascii", offset + 4, offset + 8);
    const dataStart = offset + 8;
    const dataEnd = dataStart + length;
    const crcEnd = dataEnd + 4;
    if (crcEnd > png.length) {
      fail(`chunk ${type} at offset ${offset} is truncated (needs ${crcEnd} bytes, file has ${png.length})`);
    }
    const storedCrc = png.readUInt32BE(dataEnd);
    const computedCrc = crc32(png.subarray(offset + 4, dataEnd));
    if (storedCrc !== computedCrc) {
      fail(`chunk ${type} at offset ${offset} has a bad CRC32 (stored ${storedCrc}, computed ${computedCrc})`);
    }

    if (type === "IHDR") {
      if (seenIhdr) fail("duplicate IHDR chunk");
      if (offset !== 8) fail("IHDR is not the first chunk");
      if (length !== 13) fail(`IHDR length is ${length}, expected 13`);
      seenIhdr = true;
      width = png.readUInt32BE(dataStart);
      height = png.readUInt32BE(dataStart + 4);
      const bitDepth = png[dataStart + 8];
      const colorType = png[dataStart + 9];
      const compression = png[dataStart + 10];
      const filter = png[dataStart + 11];
      const interlace = png[dataStart + 12];
      if (width !== EXPECTED_WIDTH || height !== EXPECTED_HEIGHT) {
        fail(`IHDR dimensions are ${width}x${height}, expected ${EXPECTED_WIDTH}x${EXPECTED_HEIGHT}`);
      }
      if (bitDepth !== EXPECTED_BIT_DEPTH) {
        fail(`IHDR bit depth is ${bitDepth}, expected ${EXPECTED_BIT_DEPTH}`);
      }
      if (colorType !== EXPECTED_COLOR_TYPE) {
        fail(`IHDR color type is ${colorType}, expected ${EXPECTED_COLOR_TYPE} (RGB)`);
      }
      if (compression !== 0 || filter !== 0) {
        fail(`IHDR compression/filter must be 0/0, got ${compression}/${filter}`);
      }
      if (interlace !== 0 && interlace !== 1) {
        fail(`IHDR interlace is ${interlace}, expected 0 or 1`);
      }
    } else if (type === "IDAT") {
      if (!seenIhdr) fail("IDAT appears before IHDR");
      seenIdat = true;
      idatBytes += length;
    } else if (type === "IEND") {
      if (length !== 0) fail(`IEND length is ${length}, expected 0`);
      if (crcEnd !== png.length) fail("trailing bytes after IEND");
      seenIend = true;
      break;
    }

    offset = crcEnd;
  }

  if (!seenIhdr) fail("no IHDR chunk found");
  if (!seenIdat || idatBytes === 0) fail("no IDAT data found (empty image data)");
  if (!seenIend) fail("no IEND chunk found (truncated PNG)");

  // 3. Copy to the harness output directory.
  const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
  const outPath = join(outDir, "entry.png");
  try {
    mkdirSync(outDir, { recursive: true });
    writeFileSync(outPath, png);
  } catch (err) {
    fail(`cannot write ${outPath}: ${(err as Error).message}`);
  }

  // 4. Confirm the copy landed byte-identical.
  let copied: Buffer;
  try {
    copied = readFileSync(outPath);
  } catch (err) {
    fail(`cannot read back ${outPath}: ${(err as Error).message}`);
  }
  if (!copied.equals(png)) {
    fail(`${outPath} does not match entry.png after copy`);
  }

  console.log(
    `main.ts: OK: entry.png is a valid ${width}x${height} 8-bit RGB PNG (${png.length} bytes) -> ${outPath}`,
  );
}

try {
  main();
} catch (err) {
  fail(`unexpected error: ${(err as Error).message}`);
}
