// タンク たいせん (シューティング): タンクで たまを うちあう。さきに あてた ほうが かち。きいろい レンガは こわせる
// 1P = あか (1P の コントローラー)、2P = みずいろ (2P の コントローラー)。1 にんの ときは コンピュータが 2P
palette.bg([0x0F, 0x12, 0x28, 0x30]);
palette.sprite([0x0F, 0x16, 0x06, 0x30, 0x0F, 0x2C, 0x0C, 0x30, 0x0F, 0x30, 0x28, 0x16, 0x0F, 0x30, 0x30, 0x30]);
// ます (16 × 16 = タイル 4 まい): 1〜4 かべ、5〜8 レンガ
tile.set(1, ["11111111","13333331","13111111","13111111","13111111","13111111","13111111","11111111"]);
tile.set(2, ["11111111","33333311","11111131","11111131","11111131","11111131","11111131","11111111"]);
tile.set(3, ["11111111","13111111","13111111","13111111","13111111","13111111","11333331","11111111"]);
tile.set(4, ["11111111","11111131","11111131","11111131","11111131","11111131","33333331","11111111"]);
tile.set(5, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(6, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(7, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
tile.set(8, ["22222220","22222220","22222220","00000000","22202222","22202222","22202222","00000000"]);
// タンク (16 × 16 = スプライト 4 まい) と ほうしん・たま・ばくはつ
sprite.set(1, ["11011011","11011011","22222222","22111111","22111111","22111133","22111133","22111133"]);
sprite.set(2, ["11011011","11011011","22222222","11111122","11111122","33111122","33111122","33111122"]);
sprite.set(3, ["22111133","22111133","22111133","22111111","22111111","22222222","11011011","11011011"]);
sprite.set(4, ["33111122","33111122","33111122","11111122","11111122","22222222","11011011","11011011"]);
sprite.set(5, ["00000000","00000000","00000000","33333333","33333333","00000000","00000000","00000000"]);   // よこの ほうしん
sprite.set(6, ["00011000","00011000","00011000","00011000","00011000","00011000","00011000","00011000"]);   // たての ほうしん
sprite.set(7, ["00000000","00000000","00333300","00333300","00333300","00333300","00000000","00000000"]);   // たま
sprite.set(8, ["30030030","03033030","00333300","33300333","33300333","00333300","03033030","30030030"]);   // ばくはつ
// めいろ: 16 × 14 ます。w = かべ (こわれない)、k = レンガ。1 行 16 ビット
const w = new Array(14).fill(0), kb = new Array(14).fill(0);
// ひだり はんぶん (8 れつ) の かたち。0 なし 1 かべ 2 レンガ。みぎは まわして おなじ
const mp = bytes([0,0,0,0,0,0,0,0, 0,0,0,2,0,0,0,0, 0,1,0,2,0,0,1,0, 0,1,0,0,0,2,2,0, 0,0,0,2,0,0,0,0, 0,0,0,2,0,1,0,2, 0,0,0,0,0,1,0,0, 0,1,0,2,0,0,0,0, 0,1,0,2,0,2,2,0, 0,0,0,0,0,0,1,0, 0,2,2,0,1,0,0,0, 0,0,0,0,0,0,0,0]);
const tx = [0, 0], ty = [0, 0], td = [0, 0], mv = [0, 0], ox = [0, 0], oy = [0, 0], ba = [0, 0], bx = [0, 0], by = [0, 0], bd = [0, 0], pf = [0, 0], ht = [0, 0], win = [0, 0];
const ddx = [0, 1, 0, -1], ddy = [-1, 0, 1, 0];
let ns = 0, i = 0, j = 0, k = 0, p = 0, d = 0, t = 0, now = 0, was = 0, two = 0, sel = 0, hd = 0, nx = 0, ny = 0, q = 0, e = 0, cx = 0, cy = 0, f = 0, c = 0;
function isw(cx, cy) { return (w[cy] & (1 << cx)) !== 0; }
function isk(cx, cy) { return (kb[cy] & (1 << cx)) !== 0; }
function cell(cx, cy, n) { tile.put(cx * 2, cy * 2 + 2, n); tile.put(cx * 2 + 1, cy * 2 + 2, n ? n + 1 : 0); tile.put(cx * 2, cy * 2 + 3, n ? n + 2 : 0); tile.put(cx * 2 + 1, cy * 2 + 3, n ? n + 3 : 0); }
function cls() { for (j = 0; j < 30; j++) for (k = 0; k < 32; k++) tile.put(k, j, 0); for (k = 0; k < 14; k++) sprite.hide(k); }
function waitf(f) { for (q = 0; q < f; q++) vsync(); }
function hud() { print(1, 1, "1P"); print(4, 1, win[0]); print(10, 1, "タンク たいせん"); if (two) print(25, 1, "2P"); else print(24, 1, "CPU"); print(28, 1, win[1]); }
// タンク p を かく (ox, oy は ドットの ばしょ)
function drawt(p) {
  c = p; i = ox[p]; j = oy[p] + 15; e = p * 5;
  sprite.put(e, 1, i, j, c); sprite.put(e + 1, 2, i + 8, j, c); sprite.put(e + 2, 3, i, j + 8, c); sprite.put(e + 3, 4, i + 8, j + 8, c);
  d = td[p];
  if (d === 0) sprite.put(e + 4, 6, i + 4, j - 6, 2); else if (d === 2) sprite.put(e + 4, 6, i + 4, j + 14, 2);
  else if (d === 1) sprite.put(e + 4, 5, i + 14, j + 4, 2); else sprite.put(e + 4, 5, i - 6, j + 4, 2);
}
function pressed2() { return strig(0) || strig(1) || ((pad() | pad(1)) & 16) || touch.down() ? 1 : 0; }
function mdraw() { if (sel) { print(5, 17, " "); print(5, 19, "→"); } else { print(5, 17, "→"); print(5, 19, " "); } }
function title() {
  cls();
  print(9, 5, "タンク たいせん");
  print(3, 8, "じゅうじキーで うごく");
  print(3, 9, "A で たまを うつ");
  print(3, 10, "きいろい レンガは こわせる");
  print(3, 11, "さきに あてた ほうが かち");
  print(7, 17, "1 にん (コンピュータと)");
  print(7, 19, "2 にん (ふたりで)");
  print(4, 23, "うえ したで えらんで A");
  ox[0] = 88; oy[0] = 104; td[0] = 1; ox[1] = 152; oy[1] = 104; td[1] = 3; drawt(0); drawt(1);
  ns = 0; if (net.on()) { sel = 1; ns = 1; }
  mdraw(); was = 1;
  while (true) {
    // ネット対戦が とちゅうから はじまっても「2 にん」に する
    if (net.on() && ns === 0) { ns = 1; sel = 1; mdraw(); }
    k = pad() | pad(1);
    if (k & 8) { if (sel) { sel = 0; mdraw(); beep(300); } }
    else if (k & 4) { if (sel === 0) { sel = 1; mdraw(); beep(300); } }
    if (k & 32) { if (hd === 0) { sel = 1 - sel; mdraw(); beep(300); } hd = 1; } else hd = 0;
    now = pressed2();
    if (now && was === 0) { if (touch.down()) { t = touch.y(); if (t >= 128 && t < 144) sel = 0; else if (t >= 144 && t < 160) sel = 1; } break; }
    was = now; rnd(2); vsync();
  }
  two = sel; win[0] = 0; win[1] = 0;
}
// うごける ます か (かべ・レンガ・タンク)
function okc(p, cx, cy) {
  if (isw(cx, cy) || isk(cx, cy)) return 0;
  q = 1 - p; if (cx === tx[q] && cy === ty[q]) return 0;
  if (mv[q] && cx === tx[q] + ddx[td[q]] && cy === ty[q] + ddy[td[q]]) return 0;
  return 1;
}
function round() {
  cls(); hud();
  for (j = 0; j < 14; j++) { w[j] = 0; kb[j] = 0; }
  for (j = 0; j < 14; j++) { w[j] = w[j] | 1 | 32768; }
  w[0] = -1; w[13] = -1;
  for (j = 0; j < 12; j++) for (i = 0; i < 8; i++) {
    k = mp[j * 8 + i]; if (k === 0) continue;
    cx = i; cy = j + 1; if (cx === 0) continue;
    if (k === 1) { w[cy] = w[cy] | (1 << cx); w[13 - cy] = w[13 - cy] | (1 << (15 - cx)); }
    else { kb[cy] = kb[cy] | (1 << cx); kb[13 - cy] = kb[13 - cy] | (1 << (15 - cx)); }
  }
  for (j = 0; j < 14; j++) for (i = 0; i < 16; i++) { if (isw(i, j)) cell(i, j, 1); else if (isk(i, j)) cell(i, j, 5); }
  tx[0] = 1; ty[0] = 6; td[0] = 1; tx[1] = 14; ty[1] = 7; td[1] = 3;
  for (p = 0; p < 2; p++) { mv[p] = 0; ba[p] = 0; ht[p] = 0; pf[p] = 1; ox[p] = tx[p] * 16; oy[p] = ty[p] * 16; drawt(p); sprite.hide(10 + p); }
  for (k = 3; k > 0; k--) { print(22, 1, k); beep(200); waitf(40); }
  print(22, 1, " "); hud(); beep(100);
  bgm("T132V10L8[O5C4E4G4E4FGAFG4E4C4E4G4>C4<BAGFE4D4C4E4G4E4FGAFG4E4DEFDE4C4C4<G4>C2]0", "T132L8[O3C4>C4<C4>C4<F4>F4<F4>F4<C4>C4<C4>C4<G4>G4<G4>G4<C4>C4<C4>C4<F4>F4<F4>F4<G4>G4<G4>G4<C4>C4<C4>C4<]0", "T132V5L8[O4RERERERERARARARARERERERERBRBRBRBRERERERERARARARARBRBRBRBRERERERE]0");
  while (ht[0] === 0 && ht[1] === 0) {
    for (p = 0; p < 2; p++) {
      // うごき
      if (mv[p]) {
        ox[p] += ddx[td[p]] * 2; oy[p] += ddy[td[p]] * 2; mv[p]--;
        if (mv[p] === 0) { tx[p] += ddx[td[p]]; ty[p] += ddy[td[p]]; }
        drawt(p);
      } else {
        d = -1; f = 0;
        if (p === 1 && two === 0) { cpu(); }
        else {
          if (p === 0) { k = stick(0); f = strig(0) ? 1 : 0; } else { k = stick(1); f = strig(1) ? 1 : 0; }
          if (k === 1) d = 0; else if (k === 3) d = 1; else if (k === 5) d = 2; else if (k === 7) d = 3;
        }
        if (d >= 0) { td[p] = d; if (okc(p, tx[p] + ddx[d], ty[p] + ddy[d])) mv[p] = 8; drawt(p); }
        if (f && pf[p] === 0 && ba[p] === 0) { ba[p] = 1; bd[p] = td[p]; bx[p] = ox[p] + 4 + ddx[bd[p]] * 10; by[p] = oy[p] + 4 + ddy[bd[p]] * 10; beep(40); }
        pf[p] = f;
      }
      // たま
      if (ba[p]) shot(p);
    }
    vsync();
  }
  // ばくはつ
  for (p = 0; p < 2; p++) if (ht[p]) { for (k = 0; k < 4; k++) sprite.put(p * 5 + k, 8, ox[p] + (k & 1) * 8, oy[p] + 15 + (k >> 1) * 8, 3); }
  bgm.stop(); beep(900); rumble(30); waitf(60);
  if (ht[0] && ht[1]) print(11, 12, " ひきわけ ");
  else if (ht[1]) { win[0]++; print(10, 12, " 1P の かち! "); }
  else { win[1]++; if (two) print(10, 12, " 2P の かち! "); else print(9, 12, " CPU の かち! "); }
  hud();
}
// たまを 3 ドット すすめる。かべ・レンガ・タンク・あいての たま
function shot(p) {
  bx[p] += ddx[bd[p]] * 3; by[p] += ddy[bd[p]] * 3;
  cx = (bx[p] + 4) >> 4; cy = (by[p] + 4) >> 4;
  if (isw(cx, cy)) { ba[p] = 0; sprite.hide(10 + p); return; }
  if (isk(cx, cy)) { kb[cy] = kb[cy] & ((1 << cx) ^ -1); cell(cx, cy, 0); ba[p] = 0; sprite.hide(10 + p); beep(150); return; }
  q = 1 - p;
  if (Math.abs(bx[p] + 4 - ox[q] - 8) < 9 && Math.abs(by[p] + 4 - oy[q] - 8) < 9) { ht[q] = 1; ba[p] = 0; sprite.hide(10 + p); return; }
  if (ba[q] && Math.abs(bx[p] - bx[q]) < 6 && Math.abs(by[p] - by[q]) < 6) { ba[p] = 0; ba[q] = 0; sprite.hide(10); sprite.hide(11); beep(20); return; }
  sprite.put(10 + p, 7, bx[p], by[p] + 15, 2);
}
// コンピュータ: ならんだら うつ。それ いがいは ちかづく。ふさがって いたら レンガを うつ か ほかの みちへ
function cpu() {
  if (tx[1] === tx[0] || ty[1] === ty[0]) {
    if (tx[1] === tx[0]) d = ty[0] < ty[1] ? 0 : 2; else d = tx[0] < tx[1] ? 3 : 1;
    if (td[1] !== d) { td[1] = d; d = -1; drawt(1); } else { d = -1; f = rnd(6) === 0 ? 1 : 0; pf[1] = 0; }
    if (rnd(4) === 0) d = rnd(4);
    return;
  }
  if (rnd(3) === 0) d = rnd(4);
  else if (rnd(2)) d = tx[0] < tx[1] ? 3 : 1;
  else d = ty[0] < ty[1] ? 0 : 2;
  nx = tx[1] + ddx[d]; ny = ty[1] + ddy[d];
  if (isk(nx, ny) && td[1] === d) { f = 1; pf[1] = 0; d = -1; }
}
title();
while (true) {
  round();
  print(6, 17, " A で つぎの しょうぶ ");
  print(6, 19, " セレクトで さいしょへ ");
  was = 1;
  while (true) {
    k = pad() | pad(1); if (k & 32) { title(); break; }
    now = pressed2(); if (now && was === 0) break; was = now; vsync();
  }
}
