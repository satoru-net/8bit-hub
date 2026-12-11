// MCP (mcp.cgi) から 呼ぶ: 標準入力の ROM を jsnes で 動かして、START を 押し、240 コマめ ごろの 画面を PPM (256×240) で 出す
// 画面が ほとんど 1 色なら もう 少し 進めて 撮る (タイトルの あとの 画面に なる ように)
const fs = require('fs'), jsnes = require(__dirname + '/../jsnes.min.js');
const rom = fs.readFileSync(0); let fb = null;
const nes = new jsnes.NES({ onFrame: b => { fb = b; }, onAudioSample: () => {} });
nes.loadROM(rom.toString('binary'));
const C = jsnes.Controller, press = { 60: 'START', 150: 'START', 240: 'A' };
const kinds = () => { const s = new Set(); for (let i = 0; i < 61440; i += 97) s.add(fb[i]); return s.size; };
let best = null, bestK = 0;
for (let f = 1; f <= 420; f++) {
  for (const k in press) { if (f === +k) nes.buttonDown(1, C['BUTTON_' + press[k]]); if (f === +k + 8) nes.buttonUp(1, C['BUTTON_' + press[k]]); }
  if (f > 300) nes.buttonDown(1, C.BUTTON_RIGHT);
  nes.frame();
  if (f === 120 || f === 220 || f === 330 || f === 420) { const k = kinds(); if (k > bestK + 1) { bestK = k; best = Uint32Array.from(fb); } }
}
const o = Buffer.alloc(256 * 240 * 3);
for (let i = 0; i < 61440; i++) { const v = best[i]; o[i * 3] = v & 255; o[i * 3 + 1] = v >> 8 & 255; o[i * 3 + 2] = v >> 16 & 255; }
process.stdout.write(Buffer.concat([Buffer.from('P6\n256 240\n255\n'), o]));
