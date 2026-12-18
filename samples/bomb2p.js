// ばくだん めいろ (アクション): ばくだんを おいて あいてを ねらう。ばくだんは すこし たつと じゅうじに ばくはつ。ほのおに あたった ほうが まけ
// 1P = あか (1P の コントローラー)、2P = みずいろ (2P の コントローラー)。1 にんの ときは コンピュータが 2P
palette.bg([0x0F, 0x12, 0x27, 0x30]);
palette.sprite([0x0F, 0x16, 0x30, 0x06, 0x0F, 0x2C, 0x30, 0x0C, 0x0F, 0x30, 0x28, 0x16, 0x0F, 0x30, 0x30, 0x30]);
// ます (16 × 16 = タイル 4 まい): 1 かべ 5 レンガ 9 ばくだん 13 ほのお 17 ほのお アイテム 21 ばくだん アイテム
tile.set(1, ["11111111","13333331","13111111","13111111","13111111","13111111","13111111","11111111"]);
tile.set(2, ["11111111","33333311","11111131","11111131","11111131","11111131","11111131","11111111"]);
tile.set(3, ["11111111","13111111","13111111","13111111","13111111","13111111","11333331","11111111"]);
tile.set(4, ["11111111","11111131","11111131","11111131","11111131","11111131","33333331","11111111"]);
tile.set(5, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(6, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(7, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(8, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(9, ["00000000","00000000","00000011","00000111","00011111","00111111","01133111","01133111"]);
tile.set(10, ["00002200","00020000","11000000","11100000","11111000","11111100","11111110","11111110"]);
tile.set(11, ["01131111","01111111","01111111","00111111","00011111","00000111","00000000","00000000"]);
tile.set(12, ["11111110","11111110","11111110","11111100","11111000","11100000","00000000","00000000"]);
tile.set(13, ["00022222","00222222","02223333","22233333","22233333","22333333","22333333","22333333"]);
tile.set(14, ["22222000","22222200","33332220","33333222","33333222","33333322","33333322","33333322"]);
tile.set(15, ["22333333","22333333","22333333","22233333","22233333","02223333","00222222","00022222"]);
tile.set(16, ["33333322","33333322","33333322","33333222","33333222","33332220","22222200","22222000"]);
tile.set(17, ["33333333","30000000","30000020","30000222","30002232","30022333","30022333","30002333"]);
tile.set(18, ["33333333","00000003","00000003","00000003","20000003","22000003","32200003","32200003"]);
tile.set(19, ["30000233","30000022","30000000","30000000","30000000","30000000","30000000","33333333"]);
tile.set(20, ["32000003","22000003","00000003","00000003","00000003","00000003","00000003","33333333"]);
tile.set(21, ["33333333","30000000","30000000","30000011","30001111","30011311","30011111","30011111"]);
tile.set(22, ["33333333","00000003","00020003","10200003","11000003","11100003","11100003","11100003"]);
tile.set(23, ["30001111","30000111","30000000","30000000","30000000","30000000","30000000","33333333"]);
tile.set(24, ["11000003","10000003","00000003","00000003","00000003","00000003","00000003","33333333"]);
// ひと (16 × 16 = スプライト 4 まい)
sprite.set(1, ["00000222","00002222","00022222","00022222","00022111","00221212","00221111","00021111"]);
sprite.set(2, ["22200000","22220000","22222000","22222000","11122000","21212200","11112200","11112000"]);
sprite.set(3, ["00002111","00333333","03333333","03313333","00113333","00033333","00033033","00222022"]);
sprite.set(4, ["11120000","33333300","33333330","33331330","33331100","33333000","33033000","22022200"]);
// めいろ 15 × 13 ます。1 行 16 ビット: w かべ、k レンガ、hf hb レンガの 中の アイテム、rf rb 見えて いる アイテム、bm ばくだん、fl ほのお
const w = new Array(13).fill(0), k = new Array(13).fill(0), hf = new Array(13).fill(0), hb = new Array(13).fill(0), rf = new Array(13).fill(0), rb = new Array(13).fill(0), bm = new Array(13).fill(0), fl = new Array(13).fill(0);
// ばくだん 6 こ
const bx = new Array(6).fill(0), by = new Array(6).fill(0), bt = new Array(6).fill(0), bo = new Array(6).fill(0);
// ほのおの ます (cx + cy * 16) と きえる コマ
const qc = new Array(64).fill(0), qt = new Array(64).fill(0);
// コンピュータが にげみちを さがす ための 列と しらべた しるし
const sq = new Array(32).fill(0), sd = new Array(32).fill(0), vb = new Array(13).fill(0);
const tx = [0, 0], ty = [0, 0], td = [0, 0], mv = [0, 0], ox = [0, 0], oy = [0, 0], pf = [0, 0], dead = [0, 0], win = [0, 0], fr = [0, 0], bmax = [0, 0], bn = [0, 0];
const ddx = [0, 1, 0, -1], ddy = [-1, 0, 1, 0];
let ns = 0, i = 0, j = 0, n = 0, p = 0, d = 0, t = 0, now = 0, was = 0, two = 0, sel = 0, hd = 0, nx = 0, ny = 0, q = 0, e = 0, cx = 0, cy = 0, f = 0, c = 0, gf = 0, qh = 0, qe = 0, r = 0, b = 0, ok = 0, best = 0;
function hw(cx, cy) { return (w[cy] & (1 << cx)) !== 0; }
function hk(cx, cy) { return (k[cy] & (1 << cx)) !== 0; }
function hhf(cx, cy) { return (hf[cy] & (1 << cx)) !== 0; }
function hhb(cx, cy) { return (hb[cy] & (1 << cx)) !== 0; }
function hrf(cx, cy) { return (rf[cy] & (1 << cx)) !== 0; }
function hrb(cx, cy) { return (rb[cy] & (1 << cx)) !== 0; }
function hbm(cx, cy) { return (bm[cy] & (1 << cx)) !== 0; }
function hfl(cx, cy) { return (fl[cy] & (1 << cx)) !== 0; }
function cell(cx, cy, n) { let u = cx * 2 + 1, v = cy * 2 + 3; tile.put(u, v, n); tile.put(u + 1, v, n ? n + 1 : 0); tile.put(u, v + 1, n ? n + 2 : 0); tile.put(u + 1, v + 1, n ? n + 3 : 0); }
// ますを いまの ようすで かく
function redraw(cx, cy) {
  if (hfl(cx, cy)) cell(cx, cy, 13); else if (hw(cx, cy)) cell(cx, cy, 1); else if (hk(cx, cy)) cell(cx, cy, 5); else if (hbm(cx, cy)) cell(cx, cy, 9);
  else if (hrf(cx, cy)) cell(cx, cy, 17); else if (hrb(cx, cy)) cell(cx, cy, 21); else cell(cx, cy, 0);
}
function cls() { for (j = 0; j < 30; j++) for (i = 0; i < 32; i++) tile.put(i, j, 0); for (i = 0; i < 8; i++) sprite.hide(i); }
function waitf(f) { for (q = 0; q < f; q++) vsync(); }
function hud() {
  print(1, 1, "1P"); print(4, 1, win[0]); print(7, 1, "ほのお"); print(11, 1, fr[0]);
  if (two) print(18, 1, "2P"); else print(17, 1, "CPU"); print(21, 1, win[1]); print(24, 1, "ほのお"); print(28, 1, fr[1]);
}
function drawp(p) { let u = ox[p] + 8, v = oy[p] + 23, s = p * 4; sprite.put(s, 1, u, v, p); sprite.put(s + 1, 2, u + 8, v, p); sprite.put(s + 2, 3, u, v + 8, p); sprite.put(s + 3, 4, u + 8, v + 8, p); }
function pressed2() { return strig(0) || strig(1) || ((pad() | pad(1)) & 16) || touch.down() ? 1 : 0; }
function mdraw() { if (sel) { print(5, 17, " "); print(5, 19, "→"); } else { print(5, 17, "→"); print(5, 19, " "); } }
function title() {
  cls();
  print(8, 4, "ばくだん めいろ");
  print(2, 7, "A で ばくだんを おく");
  print(2, 8, "すこし たつと じゅうじに ばくはつ");
  print(2, 9, "レンガの なかに アイテムが ある");
  print(2, 10, "ほのおに あたった ほうが まけ");
  print(7, 17, "1 にん (コンピュータと)");
  print(7, 19, "2 にん (ふたりで)");
  print(4, 23, "うえ したで えらんで A");
  ox[0] = 72; oy[0] = 96; ox[1] = 152; oy[1] = 96; drawp(0); drawp(1); cell(7, 6, 9);
  ns = 0; if (net.on()) { sel = 1; ns = 1; }
  mdraw(); was = 1;
  while (true) {
    // ネット対戦が とちゅうから はじまっても「2 にん」に する
    if (net.on() && ns === 0) { ns = 1; sel = 1; mdraw(); }
    n = pad() | pad(1);
    if (n & 8) { if (sel) { sel = 0; mdraw(); beep(300); } }
    else if (n & 4) { if (sel === 0) { sel = 1; mdraw(); beep(300); } }
    if (n & 32) { if (hd === 0) { sel = 1 - sel; mdraw(); beep(300); } hd = 1; } else hd = 0;
    now = pressed2();
    if (now && was === 0) { if (touch.down()) { t = touch.y(); if (t >= 128 && t < 144) sel = 0; else if (t >= 144 && t < 160) sel = 1; } break; }
    was = now; rnd(2); vsync();
  }
  two = sel; win[0] = 0; win[1] = 0;
}
// うごける ます か
function free(cx, cy) {
  if (hw(cx, cy) || hk(cx, cy) || hbm(cx, cy)) return 0;
  return 1;
}
function round() {
  cls();
  for (j = 0; j < 13; j++) { w[j] = 0; k[j] = 0; hf[j] = 0; hb[j] = 0; rf[j] = 0; rb[j] = 0; bm[j] = 0; fl[j] = 0; }
  for (j = 0; j < 13; j++) for (i = 0; i < 15; i++) {
    if (i === 0 || j === 0 || i === 14 || j === 12 || (i % 2 === 0 && j % 2 === 0)) { w[j] = w[j] | (1 << i); continue; }
    if (i + j < 4 || i + j > 22) continue;
    if (j > 6 || (j === 6 && i > 7)) continue;
    if (rnd(10) < 6) {
      k[j] = k[j] | (1 << i); k[12 - j] = k[12 - j] | (1 << (14 - i)); r = rnd(8);
      if (r === 0) { hf[j] = hf[j] | (1 << i); hf[12 - j] = hf[12 - j] | (1 << (14 - i)); }
      else if (r === 1) { hb[j] = hb[j] | (1 << i); hb[12 - j] = hb[12 - j] | (1 << (14 - i)); }
    }
  }
  for (j = 0; j < 13; j++) for (i = 0; i < 15; i++) redraw(i, j);
  for (b = 0; b < 6; b++) bt[b] = 0;
  qh = 0; qe = 0; gf = 0;
  tx[0] = 1; ty[0] = 1; tx[1] = 13; ty[1] = 11;
  for (p = 0; p < 2; p++) { mv[p] = 0; td[p] = 2; pf[p] = 1; dead[p] = 0; fr[p] = 2; bmax[p] = 1; bn[p] = 0; ox[p] = tx[p] * 16; oy[p] = ty[p] * 16; drawp(p); }
  hud();
  for (n = 3; n > 0; n--) { print(15, 1, n); beep(200); waitf(40); }
  print(15, 1, " "); beep(100);
  bgm("T150V10L8[O5FRAR>C<AFRGRA+R>D<A+GRAR>CR<A4F4G4C4G2FRAR>C<AFRGRA+R>D<A+GRAGFGA4>C4<F4C4F2]0", "T150L8[O3F>F<F>F<F>F<F>F<G>G<G>G<G>G<G>G<F>F<F>F<F>F<F>F<C>C<C>C<C>C<C>C<F>F<F>F<F>F<F>F<G>G<G>G<G>G<G>G<C>C<C>C<C>C<C>C<F>F<F>F<F>F<F>F<]0", "T150V5L8[O4RARARARARA+RA+RA+RA+RARARARARERERERERARARARARA+RA+RA+RA+RERERERERARARARA]0");
  while (dead[0] === 0 && dead[1] === 0) {
    gf++;
    for (p = 0; p < 2; p++) {
      if (mv[p]) {
        ox[p] += ddx[td[p]] * 2; oy[p] += ddy[td[p]] * 2; mv[p]--;
        if (mv[p] === 4) { tx[p] += ddx[td[p]]; ty[p] += ddy[td[p]]; get(); }
        drawp(p);
      } else {
        d = -1; f = 0;
        if (p === 1 && two === 0) cpu();
        else {
          if (p === 0) { n = stick(0); f = strig(0) ? 1 : 0; } else { n = stick(1); f = strig(1) ? 1 : 0; }
          if (n === 1) d = 0; else if (n === 3) d = 1; else if (n === 5) d = 2; else if (n === 7) d = 3;
          if (f && pf[p]) f = 0; else pf[p] = f;
          if (f === 0 && (p === 0 ? strig(0) : strig(1)) === 0) pf[p] = 0;
        }
        if (f) put();
        if (d >= 0) { td[p] = d; nx = tx[p] + ddx[d]; ny = ty[p] + ddy[d]; if (free(nx, ny) && (nx !== tx[1 - p] || ny !== ty[1 - p])) mv[p] = 8; }
      }
    }
    // ばくだんの じかん
    for (b = 0; b < 6; b++) if (bt[b]) { bt[b]--; if (bt[b] === 0) boom(b); }
    // ほのおが きえる
    while (qh !== qe && qt[qh] <= gf) { cx = qc[qh] & 15; cy = qc[qh] >> 4; fl[cy] = fl[cy] & ((1 << cx) ^ -1); redraw(cx, cy); qh = (qh + 1) % 64; }
    for (p = 0; p < 2; p++) if (hfl(tx[p], ty[p])) dead[p] = 1;
    vsync();
  }
  for (p = 0; p < 2; p++) if (dead[p]) { e = p * 4; sprite.put(e, 1, ox[p] + 8, oy[p] + 23, 2); sprite.put(e + 1, 2, ox[p] + 16, oy[p] + 23, 2); sprite.put(e + 2, 3, ox[p] + 8, oy[p] + 31, 2); sprite.put(e + 3, 4, ox[p] + 16, oy[p] + 31, 2); }
  bgm.stop(); beep(900); rumble(30); waitf(60);
  if (dead[0] && dead[1]) print(11, 12, " ひきわけ ");
  else if (dead[1]) { win[0]++; print(10, 12, " 1P の かち! "); }
  else { win[1]++; if (two) print(10, 12, " 2P の かち! "); else print(9, 12, " CPU の かち! "); }
  hud();
}
// p が いる ますに ばくだんを おく
function put() {
  if (bn[p] >= bmax[p] || hbm(tx[p], ty[p])) return;
  for (b = 0; b < 6; b++) if (bt[b] === 0) {
    bx[b] = tx[p]; by[b] = ty[p]; bt[b] = 150; bo[b] = p; bn[p]++;
    bm[ty[p]] = bm[ty[p]] | (1 << tx[p]); redraw(tx[p], ty[p]); beep(300); return;
  }
}
// アイテムを とる
function get() {
  cx = tx[p]; cy = ty[p];
  if (hrf(cx, cy)) { rf[cy] = rf[cy] & ((1 << cx) ^ -1); if (fr[p] < 7) fr[p]++; beep(30); redraw(cx, cy); hud(); }
  if (hrb(cx, cy)) { rb[cy] = rb[cy] & ((1 << cx) ^ -1); if (bmax[p] < 4) bmax[p]++; beep(30); redraw(cx, cy); }
}
function flame(cx, cy) {
  fl[cy] = fl[cy] | (1 << cx); cell(cx, cy, 13);
  qc[qe] = cx + cy * 16; qt[qe] = gf + 24; qe = (qe + 1) % 64;
}
// ばくだん b が ばくはつ
function boom(b) {
  cx = bx[b]; cy = by[b]; bm[cy] = bm[cy] & ((1 << cx) ^ -1); bn[bo[b]]--; flame(cx, cy); beep(500);
  for (d = 0; d < 4; d++) {
    cx = bx[b]; cy = by[b];
    for (n = 0; n < fr[bo[b]]; n++) {
      cx += ddx[d]; cy += ddy[d];
      if (hw(cx, cy)) break;
      if (hk(cx, cy)) {
        k[cy] = k[cy] & ((1 << cx) ^ -1);
        if (hhf(cx, cy)) rf[cy] = rf[cy] | (1 << cx); else if (hhb(cx, cy)) rb[cy] = rb[cy] | (1 << cx);
        flame(cx, cy); break;
      }
      rf[cy] = rf[cy] & ((1 << cx) ^ -1); rb[cy] = rb[cy] & ((1 << cx) ^ -1);
      if (hbm(cx, cy)) { for (q = 0; q < 6; q++) if (bt[q] > 1 && bx[q] === cx && by[q] === cy) bt[q] = 1; }
      flame(cx, cy);
    }
  }
}
// あぶない ます か (ばくだんと おなじ れつ・ぎょうで とどく、か ほのお)
function danger(cx, cy) {
  if (hfl(cx, cy)) return 1;
  for (q = 0; q < 6; q++) if (bt[q]) {
    if (bx[q] === cx && Math.abs(by[q] - cy) <= fr[bo[q]]) return 1;
    if (by[q] === cy && Math.abs(bx[q] - cx) <= fr[bo[q]]) return 1;
  }
  return 0;
}
// あんぜんな ますへ いく さいしょの むき (ちかい じゅんに さがす)。なければ -1
function bfs(sx, sy) {
  let h = 0, tl = 0, a = 0, g = 0, ux = 0, uy = 0, vx = 0, vy = 0;
  for (a = 0; a < 13; a++) vb[a] = 0;
  vb[sy] = vb[sy] | (1 << sx);
  sq[0] = sx + sy * 16; sd[0] = -1; tl = 1;
  while (h < tl) {
    ux = sq[h] & 15; uy = sq[h] >> 4; g = sd[h]; h++;
    for (a = 0; a < 4; a++) {
      vx = ux + ddx[a]; vy = uy + ddy[a];
      if ((vb[vy] & (1 << vx)) !== 0) continue;
      vb[vy] = vb[vy] | (1 << vx);
      if (free(vx, vy) === 0 || hfl(vx, vy)) continue;
      if (vx === tx[0] && vy === ty[0]) continue;
      if (danger(vx, vy) === 0) return g < 0 ? a : g;
      if (tl < 32) { sq[tl] = vx + vy * 16; sd[tl] = g < 0 ? a : g; tl++; }
    }
  }
  return -1;
}
// コンピュータ: あぶなければ にげる。レンガや あいての そばで (にげみちが あれば) ばくだんを おく。それ いがいは あいてに ちかづく
function cpu() {
  cx = tx[1]; cy = ty[1];
  if (danger(cx, cy)) { d = bfs(cx, cy); return; }
  ok = 0;
  for (e = 0; e < 4; e++) { nx = cx + ddx[e]; ny = cy + ddy[e]; if (hk(nx, ny)) ok = 1; }
  if (Math.abs(tx[0] - cx) + Math.abs(ty[0] - cy) <= 2) ok = 1;
  if (ok && bn[1] < bmax[1] && rnd(2) === 0 && hbm(cx, cy) === 0) {
    // ためしに ばくだんを おいて、にげみちが あれば ほんとうに おく
    for (b = 0; b < 6; b++) if (bt[b] === 0) break;
    if (b < 6) {
      bx[b] = cx; by[b] = cy; bt[b] = 150; bo[b] = 1;
      e = bfs(cx, cy); bt[b] = 0;
      if (e >= 0) { f = 1; return; }
    }
  }
  if (rnd(4) === 0) return;
  if (rnd(3) === 0) e = rnd(4); else if (rnd(2)) e = tx[0] < cx ? 3 : 1; else e = ty[0] < cy ? 0 : 2;
  nx = cx + ddx[e]; ny = cy + ddy[e];
  if (free(nx, ny) && danger(nx, ny) === 0) d = e;
}
title();
while (true) {
  round();
  print(6, 17, " A で つぎの しょうぶ ");
  print(6, 19, " セレクトで さいしょへ ");
  was = 1;
  while (true) {
    n = pad() | pad(1); if (n & 32) { title(); break; }
    now = pressed2(); if (now && was === 0) break; was = now; vsync();
  }
}
