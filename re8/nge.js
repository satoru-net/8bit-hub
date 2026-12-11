// 8BIT-HUB エディタ (NesGameEditor): エディタの データ (キャラ・タイル・シーン・スクリプト) から、fcjs の JS を 作る。
//   NGE.gen(プロジェクト) → { code: 文字列, map: [ [場所, 行], ... ] (作った JS の 行 → もとの スクリプトの 場所) }
// スクリプトは ActionScript に にた 書き方: on(load) { ... } / on(enterFrame) { ... } (onClipEvent も 可)
//   this.x・this.y・this.なまえ (キャラごとの 変数)・this.hitTest("キャラ")・other.〜・this.remove()・spawn("キャラ", x, y)・gotoScene("シーン")・Key.isDown(Key.LEFT)
(function (root) {
  'use strict';
  const KEYS = { RIGHT: 1, LEFT: 2, DOWN: 4, UP: 8, START: 16, SELECT: 32, B: 64, A: 128, SPACE: 128, ENTER: 16 };
  const BUILT = { x: 'IX', _x: 'IX', y: 'IY', _y: 'IY', flip: 'IFL', vy: 'IVY', ground: 'IG' };
  // 動き方 (キャラごとに えらぶ): 0 なし (スクリプトだけ)・1 十字キー (上から 見た 形)・2 アクション (左右と A で ジャンプ)・3 落ちる だけ・4 行ったり 来たり
  const MOVES = 5, DIRS = ['l', 'r', 'u', 'd'];
  const METHODS = ['hitTest', 'remove', 'removeMovieClip', 'gotoAndStop', 'gotoAndPlay', 'stop', 'play'];

  // on(名前) { ... } (onClipEvent でも よい) を 取り出す。なければ ぜんぶ enterFrame
  function handlers(src, where) {
    const out = {}, re = /\b(?:onClipEvent|on)\s*\(\s*(\w+)\s*\)\s*\{/g; let m, found = false;
    while ((m = re.exec(src))) {
      found = true; let d = 1, i = re.lastIndex;
      for (; i < src.length && d; i++) { const c = src[i]; if (c === '{') d++; else if (c === '}') d--; else if (c === '"' || c === "'") { const q = c; for (i++; i < src.length && src[i] !== q; i++) if (src[i] === '\\') i++; } else if (c === '/' && src[i + 1] === '/') { while (i < src.length && src[i] !== '\n') i++; } }
      if (d) throw new Error(where + ': on(' + m[1] + ') の { } が 閉じて いません');
      const line = src.slice(0, re.lastIndex).split('\n').length;
      (out[m[1]] = out[m[1]] || []).push({ body: src.slice(re.lastIndex, i - 1), line });
      re.lastIndex = i;
    }
    if (!found && src.trim()) out.enterFrame = [{ body: src, line: 1 }];
    return out;
  }

  // 曲 (作曲 エディタ): { name, tempo, bars, parts: [[{ s: 何ステップめ, p: 高さ (O4C = 48), l: 長さ }], …] }。1 ステップは 16 分音符
  const LENS = [[16, '1'], [12, '2.'], [8, '2'], [6, '4.'], [4, '4'], [3, '8.'], [2, '8'], [1, '16']];
  const NOTE = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B'];
  const lenParts = n => { const o = []; for (const [k, t] of LENS) while (n >= k) { o.push(t); n -= k; } return o; };
  function songMML(sg) {
    const tempo = Math.max(40, Math.min(300, sg.tempo | 0 || 120)), total = Math.max(1, Math.min(32, sg.bars | 0 || 4)) * 16;
    const parts = (sg.parts || []).slice(0, 3).map(pt => {
      const ns = (pt || []).filter(n => n.s >= 0 && n.s < total && n.l > 0).sort((a, b) => a.s - b.s); let out = 'T' + tempo, c = 0;
      const rest = n => { for (const t of lenParts(n)) out += 'R' + t; };
      ns.forEach((n, k) => { if (n.s < c) return; if (n.s > c) rest(n.s - c);
        const end = Math.min(n.s + n.l, k + 1 < ns.length ? ns[k + 1].s : total, total), p = Math.max(0, Math.min(95, n.p | 0));
        out += 'O' + Math.floor(p / 12) + lenParts(end - n.s).map(t => NOTE[p % 12] + t).join('&'); c = end; });
      if (c < total) rest(total - c);
      return out; });
    while (parts.length > 1 && !(sg.parts[parts.length - 1] || []).length) parts.pop();
    return parts;
  }
  function gen(p) {
    const N = Math.max(4, Math.min(40, p.max || 20));
    const syms = p.syms, scenes = p.scenes, symId = {}, sceneId = {};
    syms.forEach((s, i) => { symId[s.name] = i + 1; });
    const songs = (p.songs || []).filter(sg => sg && sg.name), songId = {}; songs.forEach((sg, i) => { songId[sg.name] = i + 1; }); scenes.forEach((s, i) => { sceneId[s.name] = i; });
    const L = [], map = [];
    const add = (s, where, line) => { for (const x of String(s).split('\n')) { L.push(x); map.push(where ? [where, line] : null); if (where) line++; } };
    const props = new Set();
    // スクリプトの 1 かたまりを fcjs の JS に 書きかえる (行の 数は かえない)
    const tr = (body, where, line, self) => {
      const ln = k => line + body.slice(0, k).split('\n').length - 1;
      const bad = (k, m) => { const e = new Error(where + ' ' + ln(k) + ' 行目: ' + m); e.where = where; e.line = ln(k); throw e; };
      let s = body.replace(/\b_root\./g, '');
      s = s.replace(/\bKey\.(isDown|isPressed)\s*\(/g, (_, f) => f === 'isDown' ? 'Q_kd(' : 'Q_kp(');
      s = s.replace(/\bKey\.([A-Z]+)\b/g, (m0, k, at) => { if (!(k in KEYS)) bad(at, 'Key.' + k + ' は ありません (LEFT・RIGHT・UP・DOWN・A・B・START・SELECT)'); return String(KEYS[k]); });
      s = s.replace(/\bspawn\s*\(\s*(["'])([^"']*)\1/g, (m0, q, n, at) => { if (!symId[n]) bad(at, '「' + n + '」と いう キャラは ありません'); return 'Q_spawn(' + symId[n]; });
      s = s.replace(/\bplaySong\s*\(\s*(["'])([^"']*)\1\s*\)/g, (m0, q, n, at) => { if (!(n in songId)) bad(at, '「' + n + '」と いう 曲は ありません'); return 'Q_song(' + songId[n] + ')'; });
      s = s.replace(/\bstopSong\s*\(\s*\)/g, 'Q_song(0)');
      s = s.replace(/\bcount\s*\(\s*(["'])([^"']*)\1\s*\)/g, (m0, q, n, at) => { if (!symId[n]) bad(at, '「' + n + '」と いう キャラは ありません'); return 'Q_cnt(' + symId[n] + ')'; });
      s = s.replace(/\bcamera\s*\(/g, 'Q_setcam(');
      s = s.replace(/\bnextScene\s*\(\s*\)/g, '(Q_next = (Q_scene + 1) % ' + scenes.length + ')');
      s = s.replace(/\bgotoScene\s*\(\s*(["'])([^"']*)\1\s*\)/g, (m0, q, n, at) => { if (!(n in sceneId)) bad(at, '「' + n + '」と いう シーンは ありません'); return '(Q_next = ' + sceneId[n] + ')'; });
      s = s.replace(/\b(this|other)\s*\.\s*([A-Za-z_]\w*)(\s*\()?/g, (m0, who, k, call, at) => {
        if (who === 'this' && !self) bad(at, 'ここでは this は 使えません (キャラの スクリプトの 中だけ)');
        const ix = who === 'this' ? 'Q_i' : 'Q_o';
        if (call) {
          if (k === 'hitTest') return 'Q_hit(' + ix + ', ';
          if (k === 'remove' || k === 'removeMovieClip') return 'Q_rm(' + ix;
          if (k === 'gotoAndStop') return 'Q_gs(' + ix + ', 0, ';
          if (k === 'gotoAndPlay') return 'Q_gs(' + ix + ', 1, ';
          if (k === 'stop') return 'Q_pl(' + ix + ', 0';
          if (k === 'play') return 'Q_pl(' + ix + ', 1';
          bad(at, who + '.' + k + '() は ありません');
        }
        if (k === '_currentframe') return '(IF[' + ix + '] + 1)';
        if (BUILT[k] && (PG || (k !== 'vy' && k !== 'ground'))) return BUILT[k] + '[' + ix + ']';
        if (METHODS.includes(k)) bad(at, who + '.' + k + ' は ( ) を つけて 呼びます');
        props.add(k); return 'P_' + k + '[' + ix + ']';
      });
      // hitTest("名前") の 名前を 番号に。Q_hit(Q_i, "coin") → Q_hit(Q_i, 3)
      s = s.replace(/Q_hit\((Q_[io]), \s*(["'])([^"']*)\2\s*\)/g, (m0, ix, q, n, at) => { if (!symId[n]) bad(at, '「' + n + '」と いう キャラは ありません'); return 'Q_hit(' + ix + ', ' + symId[n] + ')'; });
      // Q_gs(Q_i, 0, ) のように 引数が ない ときは 1 コマめ
      s = s.replace(/Q_gs\((Q_[io]), ([01]), \s*\)/g, 'Q_gs($1, $2, 1)');
      return s;
    };

    // パレット
    const pal = p.pal || {};
    if (pal.bg) add('palette.bg([' + pal.bg.join(', ') + ']);');
    if (pal.spr) add('palette.sprite([' + [].concat(...pal.spr).join(', ') + ']);');
    // タイル (背景): タイル k は 番号 k + 1
    const rows8 = (px, w, ox, oy) => { const r = []; for (let y = 0; y < 8; y++) { let t = ''; for (let x = 0; x < 8; x++) t += px[(oy + y) * w + ox + x] || '0'; r.push('"' + t + '"'); } return '[' + r.join(', ') + ']'; };
    // 16×16 の タイルは 8×8 の 4 まい (左上・右上・左下・右下)。マップの 数は タイルの 番号 + 256 × 何まいめ
    const tb = []; let tn = 1;
    (p.tiles || []).forEach(t => { tb.push(tn); if (t.size === 16) for (const [ox, oy] of [[0, 0], [8, 0], [0, 8], [8, 8]]) add('tile.set(' + tn++ + ', ' + rows8(t.px, 16, ox, oy) + ');'); else add('tile.set(' + tn++ + ', ' + rows8(t.px, 8, 0, 0) + ');'); });
    if (tn > 200) throw new Error('背景の タイルが 多すぎます (8×8 で 199 まいまで)');
    const chrOf = v => { const t = (v | 0) & 255, q = (v | 0) >> 8, o = p.tiles[t - 1]; return !t || !o ? 0 : tb[t - 1] + (o.size === 16 ? q & 3 : 0); };
    // キャラの 絵: 16 ドットの 絵は 左上・右上・左下・右下の 4 まい
    let sp = 1; const base = [], per = [];
    // 大きい キャラは 8×8 を 横・たて に ならべる (左上から 右へ、下の 行へ)
    const sz = s => [8, 16, 24, 32].includes(s.size) ? s.size : 8;
    syms.forEach(s => { base.push(sp); const c = sz(s) / 8; per.push(c * c);
      s.frames.forEach(f => { for (let r = 0; r < c; r++) for (let q = 0; q < c; q++) add('sprite.set(' + sp++ + ', ' + rows8(f, c * 8, q * 8, r * 8) + ');'); }); });
    if (sp > 256) throw new Error('キャラの 絵が 多すぎます (8 ドットの 絵で 255 まいまで)');
    // 変わらない 表は ROM の バイト表 (メモリを 使わない)。0〜255 だけ
    const arr = (n, a) => add('const ' + n + ' = bytes([' + (a.length ? a : [0]).map(v => Math.max(0, Math.min(255, v | 0))).join(', ') + ']);');
    arr('SB', base); arr('SQ', per); arr('SW', syms.map(sz)); arr('SP', syms.map(s => s.pal & 3));
    arr('SA', syms.map(s => s.anim | 0)); arr('NF', syms.map(s => s.frames.length));
    // 動き方・かべ・となりの シーンを 使う ときだけ、その ための 配列を 作る (メモリが 1024 バイトしか ない)
    const mv = s => { const m = s.move | 0; return m > 0 && m < MOVES ? m : 0; };
    const PH = syms.some(mv), PG = syms.some(s => mv(s) >= 2); // PG: 重力を 使う キャラが いる
    const IA = ['IX', 'IY', 'IS', 'IF', 'IT', 'IL', 'IPL', 'IFL'].concat(PG ? ['IVY', 'IYS', 'IG'] : []);
    for (const a of IA) add('const ' + a + ' = new Array(' + N + ').fill(0);');
    if (PH) {
      arr('SM', syms.map(mv)); arr('SS', syms.map(s => Math.max(1, Math.min(4, s.speed || 2)))); if (PG) arr('SJ', syms.map(s => Math.max(1, Math.min(5, s.jump || 3)) + 3));
      add('const BIT = bytes([1, 2, 4, 8, 16, 32, 64, 128]);');
      const nb = []; scenes.forEach(sc => DIRS.forEach(d => { const n = sc.next && sc.next[d]; nb.push(n && n in sceneId ? sceneId[n] : -1); }));
      if (nb.length > 127) throw new Error('となりの シーンを 使う ときは、シーンは 31 こ まで です');
      arr('NB', nb.map(v => v + 1)); // 0 は なし
    }
    const propAt = L.length; // キャラの 変数は あとで ここに 入れる
    // マップは ROM の 表に 入れる。たて 1 列ずつ 「何マス・タイル」の くりかえし (MAPD)。MAPO は 各列の 始まり、WALLD は 各列の かべ (4 バイト = 30 マス)
    const md = [], mo = [], wd = [], sceneCols = [], sceneBase = [];
    scenes.forEach(sc => { const W = Math.max(1, Math.min(8, sc.w | 0 || 1)), C = W * 32, mp = sc.map || []; sceneCols.push(C); sceneBase.push(mo.length / 2);
      for (let x = 0; x < C; x++) { mo.push(md.length & 255, md.length >> 8); let y = 0, wb = [0, 0, 0, 0];
        while (y < 30) { const t = chrOf(mp[y * C + x]); let n = 1; while (y + n < 30 && chrOf(mp[(y + n) * C + x]) === t) n++; md.push(n, t); y += n; }
        for (let y2 = 0; y2 < 30; y2++) { const tt = (mp[y2 * C + x] | 0) & 255; if (tt && p.tiles[tt - 1] && p.tiles[tt - 1].wall) wb[y2 >> 3] |= 1 << (y2 & 7); }
        wd.push(...wb); } });
    if (md.length > 60000) throw new Error('マップが 大きすぎます');
    const hex = a => a.map(v => v.toString(16).padStart(2, '0')).join('');
    add('const MAPD = bytes("' + hex(md) + '");'); add('const MAPO = bytes("' + hex(mo) + '");'); if (PH) add('const WALLD = bytes("' + hex(wd) + '");');
    add('let Q_cam = 0, Q_cols = 32, Q_xmax = 255, Q_mo = 0, Q_cl = 0, Q_cr = 0, Q_fol = 1, Q_defer = 0, Q_cx = 0, Q_cy = 0, Q_cn = 0, Q_ct = 0, Q_cb = 0;');
    if (PH) add('let Q_tn = -1, Q_ts = 0, Q_tx = 0, Q_ty = 0, Q_tf = 0, Q_tv = 0, Q_m = 0, Q_wd = 0, Q_sp = 0, Q_e = 0, Q_dx = 0, Q_dy = 0, Q_r = 0, Q_a = 0, Q_b = 0, Q_hx = 0, Q_hy = 0, Q_te = 0;');
    add('let Q_next = -1, Q_o = 0, Q_pad = 0, Q_padw = 0, Q_k = 0, Q_s = 0, Q_t = 0, Q_c = 0, Q_n = 0, Q_last = 0, Q_scene = 0, Q_top = 0, Q_x = 0, Q_y = 0, Q_w = 0, Q_k2 = 0, Q_a2 = 0;');
    // ゲーム全体の スクリプト (変数・関数)。いちばん 外に そのまま
    if (p.global && p.global.trim()) add(tr(p.global, 'ゲーム全体', 1, false), 'ゲーム全体', 1);
    add(`function Q_kd(k) { return (Q_pad & k) !== 0 ? 1 : 0; }
function Q_kp(k) { return (Q_pad & k) !== 0 && (Q_padw & k) === 0 ? 1 : 0; }
function Q_spawn(s, x, y) {
  for (let j = 0; j < ${N}; j++) if (!IS[j]) { IS[j] = s; IX[j] = x; IY[j] = y; IF[j] = 0; IT[j] = 0; IL[j] = 1; IPL[j] = 1; IFL[j] = 0;@PHCLR@@PROPCLR@ if (j >= Q_top) Q_top = j + 1; return j; }
  return -1;
}
function Q_rm(i) { IS[i] = 0; return 0; }
function Q_setcam(x) { Q_fol = 0; Q_cam = x; return 0; }
function Q_cnt(s) { let n = 0; for (let j = 0; j < Q_top; j++) if (IS[j] === s) n++; return n; }
function Q_gs(i, pl, f) { IF[i] = f - 1; IT[i] = 0; IPL[i] = pl; return 0; }
function Q_pl(i, pl) { IPL[i] = pl; return 0; }
function Q_hit(i, s) {
  let w = SW[IS[i] - 1], v = SW[s - 1], x0 = IX[i] - v, y0 = IY[i] - v, x1 = IX[i] + w, y1 = IY[i] + w, a = 0;
  for (let j = 0; j < Q_top; j++) if (IS[j] === s) { a = IX[j];
    if (a > x0) if (a < x1) { a = IY[j]; if (a > y0) if (a < y1) if (j !== i) { Q_o = j; return 1; } } }
  return 0;
}`);
    if (PH) add(`// かべ: 0 なし、1 かべの タイル、2 画面の はし
function isWall(x, y) {
  if (x < 0) return 0; if (x > Q_xmax) return 0; if (y < 0) return 0; if (y > 239) return 0;
  return (WALLD[((Q_mo + (x >> 3)) << 2) + (y >> 6)] & BIT[(y >> 3) & 7]) !== 0 ? 1 : 0;
}
function Q_solid(x0, x1, y0, y1) {
  if (x0 < 0) return 2; if (x1 > Q_xmax) return 2; if (y0 < 8) return 2; if (y1 > 231) return 2;
  x0 = x0 >> 3; x1 = x1 >> 3; y0 = y0 >> 3; y1 = y1 >> 3;
  for (let tx = x0; tx <= x1; tx++) { Q_b = (Q_mo + tx) << 2; for (let ty = y0; ty <= y1; ty++) if (WALLD[Q_b + (ty >> 3)] & BIT[ty & 7]) return 1; }
  return 0;
}
// 動かして、かべに ぶつかったら かべの 手前で 止める (1 コマで 8 ドットより 少ない 動き)
function Q_mx(i) {
  Q_hx = 0; if (Q_dx === 0) return 0;
  if (Q_dx > 0) { Q_a = IX[i] + Q_wd - 1 + Q_dx; Q_r = Q_solid(Q_a, Q_a, IY[i], IY[i] + Q_wd - 1);
    if (Q_r === 0) { IX[i] += Q_dx; return 0; } Q_hx = 1; if (Q_r === 2) { Q_e = 2; IX[i] = Q_xmax + 1 - Q_wd; } else IX[i] = ((Q_a >> 3) << 3) - Q_wd; return 0; }
  Q_a = IX[i] + Q_dx; Q_r = Q_solid(Q_a, Q_a, IY[i], IY[i] + Q_wd - 1);
  if (Q_r === 0) { IX[i] = Q_a; return 0; } Q_hx = 1; if (Q_r === 2) { Q_e = 1; IX[i] = 0; } else IX[i] = ((Q_a >> 3) + 1) << 3; return 0;
}
function Q_my(i) {
  Q_hy = 0; if (Q_dy === 0) return 0;
  if (Q_dy > 0) { Q_a = IY[i] + Q_wd - 1 + Q_dy; Q_r = Q_solid(IX[i], IX[i] + Q_wd - 1, Q_a, Q_a);
    if (Q_r === 0) { IY[i] += Q_dy; return 0; } Q_hy = 1; if (Q_r === 2) { Q_e = 4; IY[i] = 232 - Q_wd; } else IY[i] = ((Q_a >> 3) << 3) - Q_wd; return 0; }
  Q_a = IY[i] + Q_dy; Q_r = Q_solid(IX[i], IX[i] + Q_wd - 1, Q_a, Q_a);
  if (Q_r === 0) { IY[i] = Q_a; return 0; } Q_hy = 1; if (Q_r === 2) { Q_e = 3; IY[i] = 8; } else IY[i] = ((Q_a >> 3) + 1) << 3; return 0;
}
function Q_phys(i) {
  Q_m = SM[Q_w - 1]; Q_wd = SW[Q_w - 1]; Q_sp = SS[Q_w - 1]; Q_e = 0; Q_dx = 0; Q_dy = 0;
  if (Q_m <= 2) { if (Q_pad & 2) { Q_dx = -Q_sp; IFL[i] = 1; } else if (Q_pad & 1) { Q_dx = Q_sp; IFL[i] = 0; } }
  if (Q_m === 1) {
    if (Q_pad & 8) Q_dy = -Q_sp; else if (Q_pad & 4) Q_dy = Q_sp;
    Q_mx(i); Q_my(i);
  }@G1@ else {
    if (Q_m === 4) { if (IFL[i]) Q_dx = -Q_sp; else Q_dx = Q_sp; }
    if (Q_m === 2) {
      if (IG[i]) if (Q_kp(128)) { IVY[i] = 0 - (SJ[Q_w - 1] << 4); IYS[i] = 0; }
      if ((Q_pad & 128) === 0) if (IVY[i] < -24) IVY[i] = -24;
    }
    Q_mx(i); if (Q_m === 4) if (Q_hx) IFL[i] = 1 - IFL[i];
    IVY[i] += 6; if (IVY[i] > 96) IVY[i] = 96;
    Q_a = IYS[i] + IVY[i];
    while (Q_a >= 16) { Q_a -= 16; Q_dy++; }
    while (Q_a < 0) { Q_a += 16; Q_dy--; }
    IYS[i] = Q_a;
    Q_my(i);
    if (Q_hy) { IVY[i] = 0; IYS[i] = 0; }
    IG[i] = Q_solid(IX[i], IX[i] + Q_wd - 1, IY[i] + Q_wd, IY[i] + Q_wd) !== 0 ? 1 : 0;
    if (IG[i]) if (IVY[i] > 0) { IVY[i] = 0; IYS[i] = 0; }
  }@G2@
  // キーで 動く キャラが 画面の はしに 来たら、となりの シーンへ
  if (Q_e) if (Q_m <= 2) if (Q_tn < 0) { Q_a = NB[(Q_scene << 2) + Q_e - 1] - 1; if (Q_a >= 0) {
    Q_tn = Q_a; Q_ts = Q_w; Q_tx = IX[i]; Q_ty = IY[i]; Q_tf = IFL[i]; Q_te = Q_e;@G3@
    if (Q_e === 2) Q_tx = 0; if (Q_e === 3) Q_ty = 232 - Q_wd; if (Q_e === 4) Q_ty = 8;@PROPSAVE@
  } }
  return 0;
}
// となりの シーンへ: 絵を かく 前に キャラを 置いて、カメラを 合わせてから かく
function Q_enter() {
  Q_defer = 1; Q_goto(Q_tn); Q_defer = 0; Q_tn = -1; Q_a = -1;
  if (Q_te === 1) Q_tx = Q_xmax + 1 - SW[Q_ts - 1];
  for (let j = 0; j < Q_top; j++) if (Q_a < 0) if (IS[j] === Q_ts) Q_a = j;
  if (Q_a < 0) Q_a = Q_spawn(Q_ts, 0, 0);
  if (Q_a >= 0) { IX[Q_a] = Q_tx; IY[Q_a] = Q_ty; IFL[Q_a] = Q_tf;@G4@ IL[Q_a] = 0;@PROPLOAD@ }
  Q_show();
  return 0;
}`);
    // 曲: 同じ 曲が 鳴って いれば そのまま。0 は 止める
    add('let Q_sg = 0;\nfunction Q_song(k) {\n  if (k === Q_sg) return 0;\n  Q_sg = k;\n  if (k === 0) bgm.stop();');
    songs.forEach((sg, i) => add('  if (k === ' + (i + 1) + ') bgm(' + songMML(sg).map(m => JSON.stringify(m)).join(', ') + ', true);'));
    add('  return 0;\n}');
    // キャラの load と enterFrame
    const H = syms.map((s, i) => { try { return handlers(s.script || '', 'キャラ「' + s.name + '」'); } catch (e) { e.where = 'キャラ「' + s.name + '」'; throw e; } });
    for (const ev of ['load', 'enterFrame']) {
      add('function Q_' + ev + '(Q_i) {\n  Q_w = IS[Q_i];');
      let first = true;
      syms.forEach((s, i) => { const hs = H[i][ev]; if (!hs) return; const w = 'キャラ「' + s.name + '」';
        add('  ' + (first ? '' : 'else ') + 'if (Q_w === ' + (i + 1) + ') {'); first = false;
        hs.forEach(h => add(tr(h.body, w, h.line, true), w, h.line)); add('  }'); });
      add('  return 0;\n}');
    }
    // シーン: 背景を かいて、キャラを 置いて、シーンの load
    const SH = scenes.map(s => handlers(s.script || '', 'シーン「' + s.name + '」'));
    scenes.forEach((sc, k) => {
      add('function Q_scene' + k + '() {');
      add('  Q_mo = ' + sceneBase[k] + '; Q_cols = ' + sceneCols[k] + '; Q_xmax = ' + (sceneCols[k] * 8 - 1) + ';');
      (sc.objs || []).forEach(o => { if (syms[o.s]) add('  Q_spawn(' + (o.s + 1) + ', ' + (o.x | 0) + ', ' + (o.y | 0) + ');'); });
      const w = 'シーン「' + sc.name + '」';
      if (sc.bgm === '-') add('  Q_song(0);'); else if (sc.bgm && songId[sc.bgm]) add('  Q_song(' + songId[sc.bgm] + ');');
      add('  return 0;\n}');
    });
    // シーンの load は 絵を かいた あと (print が 消されない ように)
    add('function Q_sload() {');
    scenes.forEach((sc, k) => { const hs = SH[k].load; if (!hs) return; const w = 'シーン「' + sc.name + '」';
      add('  if (Q_scene === ' + k + ') {'); hs.forEach(h => add(tr(h.body, w, h.line, false), w, h.line)); add('  }'); });
    add('  return 0;\n}');
    add('function Q_frameScene() {');
    scenes.forEach((sc, k) => { const hs = SH[k].enterFrame; if (!hs) return; const w = 'シーン「' + sc.name + '」';
      add('  if (Q_scene === ' + k + ') {'); hs.forEach(h => add(tr(h.body, w, h.line, false), w, h.line)); add('  }'); });
    add('  return 0;\n}');
    add(`function Q_goto(k) {
  for (let j = 0; j < ${N}; j++) IS[j] = 0;
  Q_top = 0;
  for (let j = 0; j < 64; j++) sprite.hide(j);
  Q_scene = k; Q_next = -1; Q_cam = 0; Q_fol = 1;
${scenes.map((s, k) => '  if (k === ' + k + ') Q_scene' + k + '();').join('\n')}
  if (Q_defer === 0) Q_show();
  return 0;
}
// カメラ: 横に 長い シーンでは キーで 動く キャラを 追いかける
function Q_camera() {
  if (Q_cols <= 32) { Q_cam = 0; return 0; }
  if (Q_fol) {@CAMFOL@ }
  if (Q_cam < 0) Q_cam = 0; if (Q_cam > Q_xmax - 255) Q_cam = Q_xmax - 255;
  return 0;
}
// たて 1 列 (マップの c 列め) を 画面 (64 列の 輪) に かく
function Q_col(c) {
  Q_cb = (Q_mo + c) << 1; Q_cb = MAPO[Q_cb] + (MAPO[Q_cb + 1] << 8); Q_cx = c & 63; Q_cy = 0;
  while (Q_cy < 30) { Q_cn = MAPD[Q_cb]; Q_ct = MAPD[Q_cb + 1]; Q_cb += 2; while (Q_cn > 0) { tile.put(Q_cx, Q_cy, Q_ct); Q_cy++; Q_cn--; } }
  return 0;
}
function Q_show() {
  Q_camera(); Q_cl = Q_cam >> 3; Q_cr = Q_cl + 32; if (Q_cr > Q_cols - 1) Q_cr = Q_cols - 1;
  for (let c = Q_cl; c <= Q_cr; c++) Q_col(c);
  scroll(Q_cam); Q_sload();
  return 0;
}
// 動いた 分だけ 新しい 列を かく
function Q_scrollStep() {
  if (Q_cols <= 32) return 0;
  Q_camera(); Q_a2 = Q_cam >> 3;
  while (Q_cr < Q_a2 + 32) { if (Q_cr >= Q_cols - 1) break; Q_cr++; Q_col(Q_cr); if (Q_cr - Q_cl > 63) Q_cl = Q_cr - 63; }
  while (Q_cl > Q_a2) { Q_cl--; Q_col(Q_cl); if (Q_cr - Q_cl > 63) Q_cr = Q_cl + 63; }
  scroll(Q_cam);
  return 0;
}
function Q_draw() {
  Q_n = 0;
  for (let j = 0; j < Q_top; j++) { Q_s = IS[j]; if (Q_s) {
    Q_s--; Q_t = IF[j];
    if (SA[Q_s]) if (IPL[j]) { IT[j]++; if (IT[j] >= SA[Q_s]) { IT[j] = 0; Q_t++; if (Q_t >= NF[Q_s]) Q_t = 0; IF[j] = Q_t; } }
    if (Q_t >= NF[Q_s]) { Q_t = 0; IF[j] = 0; }
    Q_x = IX[j] - Q_cam; Q_y = IY[j]; Q_c = SP[Q_s];
    if (Q_x < 0) continue; if (Q_x > 256 - SW[Q_s]) continue;
    if (SQ[Q_s] === 1) { Q_t += SB[Q_s]; if (IFL[j]) Q_c += 64; if (Q_n < 64) { sprite.put(Q_n, Q_t, Q_x, Q_y, Q_c); Q_n++; } }
@BIGDRAW@    else if (Q_n < 61) { Q_t = SB[Q_s] + (Q_t << 2);
      if (IFL[j]) Q_c += 64; sprite.put16(Q_n, Q_t, Q_x, Q_y, Q_c); Q_n += 4;
    }
  } }
  for (let j = Q_n; j < Q_last; j++) sprite.hide(j);
  Q_last = Q_n;
  return 0;
}
Q_goto(0);
while (true) {
  Q_padw = Q_pad; Q_pad = pad();
  for (Q_k = 0; Q_k < Q_top; Q_k++) if (IS[Q_k]) { if (IL[Q_k]) { IL[Q_k] = 0; Q_load(Q_k); } Q_w = IS[Q_k]; if (Q_w) {@PHCALL@ Q_enterFrame(Q_k); } }
  Q_frameScene();
  Q_scrollStep();
  Q_draw();
  if (Q_next >= 0) Q_goto(Q_next);@PHENTER@
  vsync();
}`);
    // キャラごとの 変数 (this.なまえ): 配列を 1 本ずつ
    const pl = [...props];
    L.splice(propAt, 0, ...pl.map(k => 'const P_' + k + ' = new Array(' + N + ').fill(0);')); map.splice(propAt, 0, ...pl.map(() => null));
    let code = L.join('\n').replace('@PROPCLR@', pl.map(k => ' P_' + k + '[j] = 0;').join(''))
      .replace('@BIGDRAW@', syms.some(x => sz(x) > 16) ? '    else if (SQ[Q_s] > 4) { Q_w = SW[Q_s] >> 3; Q_t = SB[Q_s] + Q_t * SQ[Q_s]; if (IFL[j]) { Q_c += 64; Q_x += SW[Q_s] - 8; }\n      for (let r = 0; r < Q_w; r++) { Q_k2 = Q_x; for (let q = 0; q < Q_w; q++) { if (Q_n < 64) { sprite.put(Q_n, Q_t, Q_k2, Q_y, Q_c); Q_n++; } Q_t++; if (IFL[j]) Q_k2 -= 8; else Q_k2 += 8; } Q_y += 8; } }\n' : '')
      .replace('@PHCLR@', PG ? ' IVY[j] = 0; IYS[j] = 0; IG[j] = 0;' : '')
      .replace('@CAMFOL@', PH ? ' Q_a2 = -1; for (let j = 0; j < Q_top; j++) if (Q_a2 < 0) if (IS[j]) if (SM[IS[j] - 1] > 0) if (SM[IS[j] - 1] <= 2) Q_a2 = j; if (Q_a2 >= 0) Q_cam = IX[Q_a2] + (SW[IS[Q_a2] - 1] >> 1) - 128;' : '')
      .replace('@PHCALL@', PH ? ' if (SM[Q_w - 1]) Q_phys(Q_k);' : '')
      .replace('@PHENTER@', PH ? '\n  else if (Q_tn >= 0) Q_enter();' : '')
      .replace('@PROPSAVE@', pl.map(k => ' Q_tp_' + k + ' = P_' + k + '[i];').join(''))
      .replace('@PROPLOAD@', pl.map(k => ' P_' + k + '[Q_a] = Q_tp_' + k + ';').join(''));
    if (PH) { code = code.replace('@G3@', PG ? ' Q_tv = IVY[i];' : '').replace('@G4@', PG ? ' IVY[Q_a] = Q_tv;' : '');
      if (!PG) code = code.slice(0, code.indexOf('@G1@')) + code.slice(code.indexOf('@G2@') + 4); else code = code.replace('@G1@', '').replace('@G2@', ''); }
    if (PH && pl.length) code = code.replace('let Q_tn = -1,', 'let ' + pl.map(k => 'Q_tp_' + k + ' = 0').join(', ') + ';\nlet Q_tn = -1,');
    return { code, map };
  }
  // fcjs の エラー (「12 行目: …」) を、もとの スクリプトの 場所に 直す
  function where(msg, map) {
    const m = /^(\d+) 行目: ([\s\S]*)$/.exec(msg) || /^([\s\S]*?)\s*\((\d+):\d+\)$/.exec(msg);
    if (!m) return { msg };
    const n = /^\d+$/.test(m[1]) ? +m[1] : +m[2], text = /^\d+$/.test(m[1]) ? m[2] : m[1], o = map[n - 1];
    return o ? { msg: o[0] + ' ' + o[1] + ' 行目: ' + text, where: o[0], line: o[1] } : { msg: '(作った JS の ' + n + ' 行目) ' + text };
  }
  // はじめての 人の ための 見本: 十字キーで 動く ネコ、コインを ひろう、おばけに あたると タイトルへ
  // 見本の 曲: ド ミ ソ ミ … (8 分音符) と ベース
  function theme() {
    const mel = [], bass = [], P = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 };
    'CEGE CEGE DFAF DFAF EGBG EGBG CEGc CEGc'.replace(/ /g, '').split('').forEach((c, k) => mel.push({ s: k * 2, p: c === 'c' ? 72 : 60 + P[c], l: 2 }));
    'C C D D E E C C'.split(' ').forEach((c, k) => bass.push({ s: k * 8, p: 36 + P[c], l: 8 }));
    return { name: 'テーマ', tempo: 150, bars: 4, parts: [mel, bass, []] };
  }
  function sample() {
    const g = rows => rows.join('');
    const cat0 = g(["0000000000000000","0010000000000100","0011000000001100","0011100000011100","0011111111111100","0011111111111100","0113311111133110","0113311111133110",
      "0111111221111110","0111112222111110","0011111111111100","0001111111111000","0001111111111000","0001100000011000","0011100000011100","0000000000000000"]);
    const cat1 = g(["0000000000000000","0010000000000100","0011000000001100","0011100000011100","0011111111111100","0011111111111100","0113311111133110","0113311111133110",
      "0111111221111110","0111112222111110","0011111111111100","0001111111111000","0001111111111000","0000110000110000","0001110000111000","0000000000000000"]);
    const coin0 = g(["00111100","01122110","11233211","11233211","11233211","11233211","01122110","00111100"]);
    const coin1 = g(["00011000","00122100","00133100","00133100","00133100","00133100","00122100","00011000"]);
    const ghost = g(["0000011111100000","0001111111111000","0011111111111100","0111111111111110","0113311111331110","0113311111331110","1111111111111111","1111111111111111",
      "1111122222211111","1111111111111111","1111111111111111","1111111111111111","1111111111111111","1101110110111011","1000100100010001","0000000000000000"]);
    // ドア: 1 コマめ しまって いる、2 コマめ あいて いる
    const door0 = g(["0002222222222000","0022222222222200","0221111111111220","0221222222221220","0221222222221220","0221222222221220","0221111111111220","0221222222221220",
      "0221222222231220","0221222222221220","0221111111111220","0221222222221220","0221222222221220","0221222222221220","0221111111111220","0222222222222220"]);
    const door1 = g(["0002222222222000","0022222222222200","0223333333333220","0223333333333220","0223333333333220","0223333333333220","0223333333333220","0223333333333220",
      "0223333333333220","0223333333333220","0223333333333220","0223333333333220","0223333333333220","0223333333333220","0223333333333220","0222222222222220"]);
    const star = g(["0000000110000000","0000001221000000","0000001221000000","0000012332100000","1111112332111111","1222222332222221","0122223333222210","0012223333222100",
      "0001223333221000","0001222332221000","0012222112222100","0012221001222100","0122210000122210","0122100000012210","0111000000001110","0000000000000000"]);
    const shot = g(["00111100","01233210","12333321","13333331","13333331","12333321","01233210","00111100"]);
    const block = g(["33333332","31111112","31111112","31111112","31111112","31111112","31111112","22222222"]);
    const grass = g(["11111111","11111111","22122212","22222222","22222222","22222222","22222222","22222222"]);
    const map = new Array(960).fill(0);
    for (let x = 0; x < 32; x++) { map[3 * 32 + x] = 1; map[27 * 32 + x] = 2; map[28 * 32 + x] = 2; }
    for (let y = 3; y < 28; y++) { map[y * 32] = 1; map[y * 32 + 31] = 1; }
    for (let x = 8; x < 14; x++) map[12 * 32 + x] = 1;
    for (let x = 18; x < 24; x++) map[19 * 32 + x] = 1;
    // ステージ2: 階段の ような 足場
    const map2 = new Array(960).fill(0);
    for (let x = 0; x < 32; x++) { map2[3 * 32 + x] = 1; map2[27 * 32 + x] = 2; map2[28 * 32 + x] = 2; }
    for (let y = 3; y < 28; y++) { map2[y * 32] = 1; map2[y * 32 + 31] = 1; }
    for (const [x0, x1, y] of [[4, 9, 22], [11, 16, 17], [18, 23, 12], [24, 29, 20], [6, 11, 9]]) for (let x = x0; x < x1; x++) map2[y * 32 + x] = 1;
    const tmap = new Array(960).fill(0);
    for (let x = 0; x < 32; x++) { tmap[27 * 32 + x] = 2; tmap[28 * 32 + x] = 2; }
    return {
      v: 1, name: 'ネコと コイン', max: 20,
      pal: { bg: [0x21, 0x2A, 0x17, 0x30], spr: [[0x21, 0x27, 0x16, 0x30], [0x21, 0x28, 0x18, 0x30], [0x21, 0x30, 0x0F, 0x10], [0x21, 0x14, 0x24, 0x30]] },
      tiles: [{ name: 'ブロック', px: block, wall: true }, { name: 'じめん', px: grass, wall: true }],
      syms: [
        { name: 'ネコ', size: 16, pal: 0, anim: 8, frames: [cat0, cat1], move: 1, speed: 2, script:
`// 動き方は 上の「動き方」で えらぶ。ここには ぶつかった ときの ことを 書く
on(enterFrame) {
  if (this.hitTest("コイン")) {
    other.remove();
    score += 1;
    print(8, 1, score);
    beep(80);
  }
  // スター (アイテム) を とると B で タマが うてる
  if (this.hitTest("スター")) {
    other.remove();
    power = 1;
    print(16, 1, "B で タマ!");
    beep(120);
  }
  if (Key.isDown(Key.LEFT)) dir = -1;
  if (Key.isDown(Key.RIGHT)) dir = 1;
  if (power == 1 && Key.isPressed(Key.B) && count("タマ") == 0) {
    spawn("タマ", this.x + 4, this.y + 4);
    beep(60);
  }
  if (this.hitTest("オバケ")) {
    beep(900);
    gotoScene("タイトル");
  }
}` },
        { name: 'コイン', size: 8, pal: 1, anim: 10, frames: [coin0, coin1], script: '' },
        { name: 'ドア', size: 16, pal: 1, anim: 0, frames: [door0, door1], script:
`// さわると 次の シーンへ (いつでも あいて いる ドア)
on(load) {
  this.gotoAndStop(2);
}
on(enterFrame) {
  if (this.hitTest("ネコ")) {
    beep(300);
    nextScene();
  }
}` },
        { name: 'カギドア', size: 16, pal: 1, anim: 0, frames: [door0, door1], script:
`// コインを ぜんぶ とると ひらく ドア
on(load) {
  this.gotoAndStop(1);
  this.open = 0;
}
on(enterFrame) {
  if (this.open == 0 && count("コイン") == 0) {
    this.open = 1;
    this.gotoAndStop(2);
    print(9, 2, "ドアが ひらいた!");
    beep(150);
  }
  if (this.open == 1 && this.hitTest("ネコ")) nextScene();
}` },
        { name: 'オバケ', size: 16, pal: 2, anim: 0, frames: [ghost], script:
`on(load) {
  this.vx = 1;
  this.vy = 1;
}
on(enterFrame) {
  this.x += this.vx;
  this.y += this.vy;
  if (this.x < 8 || this.x > 232) this.vx = -this.vx;
  if (this.y < 32 || this.y > 200) this.vy = -this.vy;
}` },
        { name: 'スター', size: 16, pal: 1, anim: 0, frames: [star], script: '' },
        { name: 'タマ', size: 8, pal: 3, anim: 0, frames: [shot], script:
`// ネコが うつ タマ。オバケに 当たると たおす
on(load) {
  this.vx = dir * 4;
}
on(enterFrame) {
  this.x += this.vx;
  if (this.x < 8 || this.x > 240) this.remove();
  if (this.hitTest("オバケ")) {
    other.remove();
    this.remove();
    score += 5;
    print(8, 1, score);
    beep(400);
  }
}` }],
      scenes: [
        { name: 'タイトル', bgm: '-', map: tmap, objs: [{ s: 0, x: 120, y: 200 }], script:
`on(load) {
  print(10, 10, "ネコと コイン");
  print(8, 16, "A ボタンで スタート");
}
on(enterFrame) {
  if (Key.isPressed(Key.A) || Key.isPressed(Key.START)) gotoScene("ステージ1");
}` },
        { name: 'ステージ1', bgm: 'テーマ', map, objs: [{ s: 0, x: 40, y: 180 }, { s: 1, x: 80, y: 60 }, { s: 1, x: 120, y: 60 }, { s: 1, x: 200, y: 120 }, { s: 1, x: 160, y: 180 }, { s: 1, x: 60, y: 140 }, { s: 4, x: 150, y: 80 }, { s: 2, x: 216, y: 200 }, { s: 5, x: 96, y: 72 }], script:
`on(load) {
  score = 0;
  power = 0;
  print(2, 1, "コイン");
  print(8, 1, score);
}` },
        { name: 'ステージ2', bgm: 'テーマ', map: map2, objs: [{ s: 0, x: 16, y: 200 }, { s: 1, x: 52, y: 160 }, { s: 1, x: 108, y: 120 }, { s: 1, x: 164, y: 80 }, { s: 1, x: 212, y: 140 }, { s: 1, x: 68, y: 56 },
          { s: 4, x: 120, y: 60 }, { s: 4, x: 200, y: 170 }, { s: 3, x: 216, y: 144 }], script:
`on(load) {
  print(2, 1, "コイン");
  print(8, 1, score);
  print(16, 1, "ぜんぶ とると ドアが ひらく");
}` },
        { name: 'クリア', bgm: '-', map: tmap, objs: [{ s: 0, x: 120, y: 200 }], script:
`on(load) {
  print(12, 10, "クリア!");
  print(9, 13, "コイン");
  print(16, 13, score);
  print(6, 17, "A ボタンで タイトルへ");
  beep(200);
}
on(enterFrame) {
  if (Key.isPressed(Key.A) || Key.isPressed(Key.START)) gotoScene("タイトル");
}` }],
      songs: [theme()],
      global: `// ゲーム全体の 変数と 関数
let score = 0;
let power = 0;  // 1 に なると タマが うてる
let dir = 1;    // ネコの 向き (-1 左、1 右)
` };
  }
  const NGE = { gen, where, handlers, sample, songMML };
  if (typeof module === 'object' && module.exports) module.exports = NGE; else root.NGE = NGE;
})(typeof self !== 'undefined' ? self : this);
