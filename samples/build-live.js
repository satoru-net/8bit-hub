// own/*.js を ROM に する: node build.js 名前 [写す コマ] [キー JSON]
const fs = require('fs'), vm = require('vm');
const ctx = vm.createContext({}); vm.runInContext(fs.readFileSync('/var/www/sites/basic-hub.satoru.net/js2basic/acorn.js', 'utf8'), ctx);
const asm = require('/var/www/sites/8bit-hub.satoru.net/asm.js'), { build } = require('/var/www/sites/8bit-hub.satoru.net/fcjs.js');
(async () => { const { NES, Controller } = await import('jsnes');
const font = JSON.parse(fs.readFileSync(__dirname + '/../font.json'));
const name = process.argv[2], src = fs.readFileSync(__dirname + '/' + name + '.js', 'utf8');
const r = build(src, { acorn: ctx.acorn, asm, font });
fs.writeFileSync(__dirname + '/' + name + '.nes', r.rom);
console.log(name, 'code bytes', r.code, 'rom', r.rom.length);
let fb = null; const au = { n: 0, loud: 0 }; const nes = new NES({ onFrame: b => { fb = b; }, onAudioSample: l => { au.n++; if (Math.abs(l) > 0.01) au.loud++; } });
nes.loadROM(Buffer.from(r.rom).toString('binary'));
// chip sim: うた チップの まね (よみこみ 60 コマ後に 2、go で 3)
{ const mm = nes.mmap, w0 = mm.write.bind(mm), l0 = mm.load.bind(mm); let st = 0, at = 0, f = 0; nes._f = () => f++; mm.write = (a, v) => { if (a >= 0x4018 && a <= 0x401E) { if (a === 0x401A) { if (v === 1) { st = 1; at = f + 60; } if (v === 2) st = 3; if (v === 3) st = 0; } return; } w0(a, v); }; mm.load = a => { if (a >= 0x401A && a <= 0x401E) { if (a === 0x401A) return st === 1 && f >= at ? (st = 2) : st; return 0; } return l0(a); }; }
const keys = JSON.parse(process.argv[4] || '[]'), shots = (process.argv[3] || '120').split(',').map(Number), last = Math.max(...shots);
for (let f = 1; f <= last; f++) {
  for (const [at, k, down] of keys) if (at === f) down ? nes.buttonDown(1, Controller['BUTTON_' + k]) : nes.buttonUp(1, Controller['BUTTON_' + k]);
  nes.frame(); nes._f && nes._f();
  if (shots.includes(f)) { const o = Buffer.alloc(256 * 240 * 3); for (let i = 0; i < 61440; i++) { const v = fb[i]; o[i * 3] = v & 255; o[i * 3 + 1] = v >> 8 & 255; o[i * 3 + 2] = v >> 16 & 255; } fs.writeFileSync(__dirname + '/' + name + '_' + f + '.ppm', Buffer.concat([Buffer.from('P6\n256 240\n255\n'), o])); }
}
console.log('audio non-silent', (au.loud / au.n).toFixed(2));
})();
