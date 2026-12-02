// Minimal ASAR reader: list / extract entries without external deps.
const fs = require('fs');
const path = require('path');

const archive = process.argv[2];
const mode = process.argv[3] || 'list';
const arg = process.argv[4] || '';
const outDir = process.argv[5] || '';

const fd = fs.openSync(archive, 'r');
const sizeBuf = Buffer.alloc(16);
fs.readSync(fd, sizeBuf, 0, 16, 0);
// Chromium pickle: [payloadSize][data...]
const headerPayloadSize = sizeBuf.readUInt32LE(4); // size of header pickle payload region
const headerBuf = Buffer.alloc(headerPayloadSize);
fs.readSync(fd, headerBuf, 0, headerPayloadSize, 8);
const jsonLen = headerBuf.readUInt32LE(4);
const jsonStr = headerBuf.slice(8, 8 + jsonLen).toString('utf8');
const header = JSON.parse(jsonStr);
const baseOffset = 8 + headerPayloadSize;

function walk(node, prefix, out) {
  for (const [name, meta] of Object.entries(node.files || {})) {
    const p = prefix ? prefix + '/' + name : name;
    if (meta.files) walk(meta, p, out);
    else out.push({ path: p, size: meta.size, offset: meta.offset, unpacked: meta.unpacked });
  }
}
const entries = [];
walk(header, '', entries);

if (mode === 'list') {
  const re = new RegExp(arg || '.');
  for (const e of entries) {
    if (re.test(e.path)) console.log(`${e.size}\t${e.unpacked ? 'U' : ' '}\t${e.path}`);
  }
  console.error(`total entries: ${entries.length}`);
} else if (mode === 'extract') {
  const re = new RegExp(arg);
  let n = 0;
  for (const e of entries) {
    if (!re.test(e.path)) continue;
    const dest = path.join(outDir, e.path);
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    const buf = Buffer.alloc(e.size);
    fs.readSync(fd, buf, 0, e.size, baseOffset + Number(e.offset || 0));
    fs.writeFileSync(dest, buf);
    n++;
  }
  console.error(`extracted ${n} files to ${outDir}`);
}
fs.closeSync(fd);
