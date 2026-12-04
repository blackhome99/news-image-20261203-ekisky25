// PNG validator for the World in One Day entry image.
// Checks the PNG file structure byte by byte: signature, IHDR (8-bit RGB),
// CRC32 of every chunk (table-driven), the IDAT chain, and IEND.
// Usage: node main.js entry.png   (or: npx tsc main.ts && node main.js entry.png)
// Exit 0 = valid PNG, exit 1 = any mismatch (message on stderr).

import * as fs from 'fs';

// --- CRC32 (IEEE 802.3, table-driven) ---
const CRC_TABLE: number[] = [];
for (let n = 0; n < 256; n++) {
  let c = n;
  for (let k = 0; k < 8; k++) {
    c = (c & 1) !== 0 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
  }
  CRC_TABLE[n] = c >>> 0;
}

function crc32(buf: Buffer, start: number, end: number): number {
  let c = 0xffffffff;
  for (let i = start; i < end; i++) {
    c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  }
  return (c ^ 0xffffffff) >>> 0;
}

function fail(msg: string): never {
  console.error('INVALID: ' + msg);
  process.exit(1);
}

function main(): void {
  const file = process.argv[2] || 'entry.png';
  let buf: Buffer;
  try {
    buf = fs.readFileSync(file);
  } catch (e) {
    fail('cannot read ' + file + ': ' + (e as Error).message);
  }

  // --- PNG signature: 89 50 4E 47 0D 0A 1A 0A ---
  const SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length < 8 || !buf.subarray(0, 8).equals(SIG)) {
    fail('bad PNG signature');
  }

  // --- chunk walk ---
  let off = 8;
  let idatCount = 0;
  let idatBytes = 0;
  let seenIhdr = false;
  let seenIend = false;
  let width = 0;
  let height = 0;

  while (off < buf.length) {
    if (off + 8 > buf.length) {
      fail('truncated chunk header at offset ' + off);
    }
    const len = buf.readUInt32BE(off);
    const type = buf.toString('ascii', off + 4, off + 8);
    // chunk type must be 4 ASCII letters
    if (!/^[A-Za-z]{4}$/.test(type)) {
      fail('chunk type not ASCII at offset ' + off + ': ' + JSON.stringify(type));
    }
    const dataStart = off + 8;
    const dataEnd = dataStart + len;
    const crcOff = dataEnd;
    if (crcOff + 4 > buf.length) {
      fail('truncated chunk ' + type + ' (length ' + len + ' overruns file)');
    }
    // CRC covers type + data
    const want = crc32(buf, off + 4, dataEnd);
    const got = buf.readUInt32BE(crcOff);
    if (want !== got) {
      fail('CRC32 mismatch in ' + type + ' chunk at offset ' + off);
    }

    if (type === 'IHDR') {
      if (seenIhdr) fail('duplicate IHDR');
      if (off !== 8) fail('IHDR is not the first chunk');
      if (len !== 13) fail('IHDR length is ' + len + ', expected 13');
      seenIhdr = true;
      width = buf.readUInt32BE(dataStart);
      height = buf.readUInt32BE(dataStart + 4);
      const bitDepth = buf[dataStart + 8];
      const colourType = buf[dataStart + 9];
      const compression = buf[dataStart + 10];
      const filter = buf[dataStart + 11];
      const interlace = buf[dataStart + 12];
      if (bitDepth !== 8) fail('IHDR bit depth is ' + bitDepth + ', expected 8');
      if (colourType !== 2) {
        fail('IHDR colour type is ' + colourType + ', expected 2 (truecolour RGB)');
      }
      if (compression !== 0) fail('IHDR compression method is ' + compression);
      if (filter !== 0) fail('IHDR filter method is ' + filter);
      if (interlace !== 0 && interlace !== 1) {
        fail('IHDR interlace method is ' + interlace);
      }
      console.log(`IHDR: ${width}x${height}, 8-bit RGB, interlace ${interlace}`);
    } else if (type === 'IDAT') {
      if (!seenIhdr) fail('IDAT before IHDR');
      if (seenIend) fail('IDAT after IEND');
      if (len === 0) fail('empty IDAT chunk at offset ' + off);
      idatCount++;
      idatBytes += len;
    } else if (type === 'PLTE') {
      fail('PLTE chunk present in a truecolour (colour type 2) PNG');
    } else if (type === 'IEND') {
      if (len !== 0) fail('IEND length is ' + len + ', expected 0');
      seenIend = true;
      if (crcOff + 4 !== buf.length) {
        fail('trailing bytes after IEND (' + (buf.length - crcOff - 4) + ' bytes)');
      }
    }
    off = crcOff + 4;
  }

  if (!seenIhdr) fail('missing IHDR');
  if (idatCount < 1) fail('no IDAT chunk found');
  if (!seenIend) fail('missing IEND');
  if (width !== 1024 || height !== 1024) {
    fail('image is ' + width + 'x' + height + ', expected 1024x1024');
  }
  console.log(`OK: ${file} is a valid 1024x1024 8-bit RGB PNG (${idatCount} IDAT chunk(s), ${idatBytes} IDAT bytes, ${buf.length} bytes total)`);
}

main();
