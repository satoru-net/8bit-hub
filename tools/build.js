// samples/名前.js を ROM (iNES、32KB) に する: node tools/build.js 名前  → samples/名前.nes
// ページ (re8/index.html) で ▶ 実行 した ときと 同じ コンパイラ (re8/fcjs.js) を 使う。node だけで 動く (ほかに 入れる もの なし)
const fs = require('fs'), vm = require('vm'), path = require('path');
const R = path.join(__dirname, '..', 're8'), S = path.join(__dirname, '..', 'samples');
const ctx = vm.createContext({});
vm.runInContext(fs.readFileSync(R + '/acorn.js', 'utf8'), ctx);
vm.runInContext(fs.readFileSync(R + '/font8.js', 'utf8') + ';this.FONT8 = FONT8;', ctx);
const asm = require(R + '/asm.js'), { build } = require(R + '/fcjs.js');
const name = process.argv[2];
if (!name) { console.log('使い方: node tools/build.js 名前 (samples/名前.js → samples/名前.nes)'); process.exit(1); }
const r = build(fs.readFileSync(S + '/' + name + '.js', 'utf8'), { acorn: ctx.acorn, asm, font: ctx.FONT8 });
fs.writeFileSync(S + '/' + name + '.nes', r.rom);
console.log(name + '.nes', r.rom.length, 'バイト (プログラム', r.code, 'バイト)');
