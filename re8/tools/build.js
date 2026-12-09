// 投稿 (hub.cgi) から 呼ぶ: 標準入力の プログラムを fcjs.js で ROM に して {ok, rom (base64), bytes} を JSON で 返す。ブラウザの ▶ 実行と 同じ 変換
const fs = require('fs'), vm = require('vm'), E = __dirname + '/../';
const ctx = vm.createContext({ window: {} }); ctx.self = ctx.window;
for (const f of ['acorn.js', 'font8.js']) vm.runInContext(fs.readFileSync(E + f, 'utf8'), ctx);
const acorn = ctx.acorn || ctx.window.acorn, font = ctx.FONT8 || ctx.window.FONT8;
const asm = require(E + 'asm.js'), fcjs = require(E + 'fcjs.js');
const src = fs.readFileSync(0, 'utf8');
try { const r = fcjs.build(src, { acorn, asm, font }); process.stdout.write(JSON.stringify({ ok: true, bytes: r.code, rom: Buffer.from(r.rom).toString('base64') })); }
catch (e) { const m = /^(\d+) 行目/.exec(e.message) || /\((\d+):\d+\)$/.exec(e.message); process.stdout.write(JSON.stringify({ ok: false, error: e.message, line: m ? +m[1] : null })); }
