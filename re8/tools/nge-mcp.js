// MCP の 窓口 (mcp.cgi) から 呼ぶ: エディタの データ (プロジェクト) を あつかう。2026-12-11
//   node nge-mcp.js check   標準入力 = プロジェクトの JSON → {ok, bytes} か {ok:false, error, where, line}
//   node nge-mcp.js samples → [{id, name, en}]
//   node nge-mcp.js sample ID → プロジェクトの JSON (オープニングの 絵は 大きいので 外す)
// エディタの ▶ (editor.html の build) と 同じ 変換: NGE.gen → fcjs.build
const fs = require('fs'), vm = require('vm'), E = __dirname + '/../';
const ctx = vm.createContext({ window: {} }); ctx.self = ctx.window;
for (const f of ['acorn.js', 'font8.js']) vm.runInContext(fs.readFileSync(E + f, 'utf8'), ctx);
const acorn = ctx.acorn || ctx.window.acorn, font = ctx.FONT8 || ctx.window.FONT8;
const asm = require(E + 'asm.js'), fcjs = require(E + 'fcjs.js'), NGE = require(E + 'nge.js');
const out = o => process.stdout.write(JSON.stringify(o));
const cmd = process.argv[2];

// AI が 書いた データの 形を 先に 確かめる (gen の 中で わかりにくい エラーに ならない ように)
function shape(p) {
  const e = [];
  if (!p || typeof p !== 'object') return ['project が オブジェクトでは ありません'];
  if (p.v !== 1) e.push('v は 1 に します');
  if (!Array.isArray(p.syms)) e.push('syms (キャラ) の 配列が ありません'); if (!Array.isArray(p.scenes) || !p.scenes.length) e.push('scenes (シーン) が 1 つも ありません');
  if (!Array.isArray(p.tiles)) p.tiles = [];
  if (e.length) return e;
  const sz = [8, 16, 24, 32], names = new Set();
  p.syms.forEach((s, i) => { const w = 'syms[' + i + ']「' + (s && s.name) + '」';
    if (!s || !s.name) { e.push(w + ': name が ありません'); return; }
    if (names.has(s.name)) e.push(w + ': name が ほかと 同じです'); names.add(s.name);
    if (!sz.includes(s.size)) e.push(w + ': size は 8・16・24・32 の どれか');
    if (!Array.isArray(s.frames) || !s.frames.length) e.push(w + ': frames (絵) が ありません');
    else s.frames.forEach((f, k) => { if (typeof f !== 'string' || f.length !== s.size * s.size || /[^0-3]/.test(f)) e.push(w + ': frames[' + k + '] は 0〜3 の 字で ' + (s.size * s.size) + ' 字 (' + s.size + '×' + s.size + ')'); }); });
  p.tiles.forEach((t, i) => { const n = t && t.size === 16 ? 16 : 8; if (!t || typeof t.px !== 'string' || t.px.length !== n * n || /[^0-3]/.test(t.px)) e.push('tiles[' + i + ']: px は 0〜3 の 字で ' + (n * n) + ' 字'); });
  const sn = new Set();
  p.scenes.forEach((sc, i) => { const w = 'scenes[' + i + ']「' + (sc && sc.name) + '」';
    if (!sc || !sc.name) { e.push(w + ': name が ありません'); return; }
    if (sn.has(sc.name)) e.push(w + ': name が ほかと 同じです'); sn.add(sc.name);
    const W = Math.max(1, Math.min(8, sc.w | 0 || 1));
    // rows: 30 本の 文字列 (よこ 32×w 字)。「.」か 空白は なし、1〜9・a〜z は タイルの 番号 (tiles の 1 ばんめ = 1)。16×16 の タイルは 2×2 の どこかを 場所で きめる
    if (Array.isArray(sc.rows)) { const C = 32 * W, m = new Array(30 * C).fill(0);
      if (sc.rows.length > 30) e.push(w + ': rows は 30 行まで');
      sc.rows.slice(0, 30).forEach((r, y) => { [...String(r)].slice(0, C).forEach((ch, x) => { if (ch === '.' || ch === ' ') return; const t = parseInt(ch, 36);
        if (!(t >= 1) || !p.tiles[t - 1]) { e.push(w + ': rows[' + y + '] の「' + ch + '」の タイルは ありません'); return; }
        m[y * C + x] = t + (p.tiles[t - 1].size === 16 ? 256 * ((y & 1) * 2 + (x & 1)) : 0); }); });
      sc.map = m; delete sc.rows; }
    if (sc.map != null && (!Array.isArray(sc.map) || sc.map.length !== 30 * 32 * W)) e.push(w + ': map は 30 行 × ' + (32 * W) + ' 列 = ' + (960 * W) + ' この 数');
    if (!Array.isArray(sc.objs)) sc.objs = [];
    sc.objs.forEach((o, k) => { if (!p.syms[o.s]) e.push(w + ': objs[' + k + '].s = ' + o.s + ' の キャラは ありません (syms の 番号、0 から)'); }); });
  return e;
}
function check(p) {
  const bad = shape(p); if (bad.length) return { ok: false, error: bad.slice(0, 20).join('\n') };
  let g; try { g = NGE.gen(p); } catch (e) { return { ok: false, error: e.message, where: e.where || null, line: e.line || null }; }
  try { const r = fcjs.build(g.code, { acorn, asm, font, opening: g.opening }); return { ok: true, bytes: r.code, project: p }; }
  catch (e) { const w = NGE.where(e.message, g.map); return { ok: false, error: w.msg, where: w.where || null, line: w.line || null }; }
}
if (cmd === 'check') { let p; try { p = JSON.parse(fs.readFileSync(0, 'utf8')); } catch (e) { out({ ok: false, error: 'JSON が 読めません' }); process.exit(0); } out(check(p)); }
else if (cmd === 'samples') out(NGE.samples.map(s => ({ id: s.id, name: s.name, en: s.en })));
else if (cmd === 'sample') { const s = NGE.samples.find(x => x.id === process.argv[3]); if (!s) out({ error: 'その 見本は ありません' }); else { const p = s.make(); delete p.opening; p.scenes.forEach(sc => { delete sc.op; delete sc.opNext; delete sc.opTime; delete sc.opSlide; delete sc.opKeys; }); out(p); } }
else if (cmd !== 'build') out({ error: 'check・build・samples・sample ID' });
// build: check と 同じ。うまく いけば fcjs の JS と ROM (base64) も 返す (投稿 用)
if (cmd === 'build') { let p; try { p = JSON.parse(fs.readFileSync(0, 'utf8')); } catch (e) { out({ ok: false, error: 'JSON が 読めません' }); process.exit(0); }
  const r = check(p); if (!r.ok) { out(r); process.exit(0); }
  const g = NGE.gen(r.project), b = fcjs.build(g.code, { acorn, asm, font, opening: g.opening });
  out({ ok: true, bytes: b.code, project: r.project, code: g.code, rom: Buffer.from(b.rom).toString('base64') }); }
