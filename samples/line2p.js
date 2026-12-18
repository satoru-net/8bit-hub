// ライン たいせん (アクション): 2 人の ラインが 走った あとは かべに なる。さきに ぶつかった ほうが まけ
// 1P = あか (1P の コントローラー)、2P = みずいろ (2P の コントローラー)。1 にんの ときは コンピュータが 2P
palette.bg([0x0F, 0x12, 0x16, 0x2C]);
tile.set(1, ["11111111","10000001","10111101","10100101","10100101","10111101","10000001","11111111"]);   // かべ
tile.set(2, ["00000000","02222220","02222220","02222220","02222220","02222220","02222220","00000000"]);   // 1P の あと
tile.set(3, ["00000000","03333330","03333330","03333330","03333330","03333330","03333330","00000000"]);   // 2P の あと
tile.set(4, ["00222200","02222220","22200222","22000022","22000022","22200222","02222220","00222200"]);   // 1P の あたま
tile.set(5, ["00333300","03333330","33300333","33000033","33000033","33300333","03333330","00333300"]);   // 2P の あたま
tile.set(6, ["20200202","02022020","20222202","02200220","22000022","02222220","20022002","02200220"]);   // ぶつかった
// マス目 よこ 32 × たて 30。1 行を 16 ビット 2 つ (m0 = 0〜15 列、m1 = 16〜31 列)。1 = かべ か ライン
const m0 = new Array(30).fill(0);
const m1 = new Array(30).fill(0);
const px = [0, 0], py = [0, 0], dx = [0, 0], dy = [0, 0], dead = [0, 0], win = [0, 0], nx = [0, 0], ny = [0, 0];
let ns = 0, i = 0, j = 0, k = 0, p = 0, d = 0, t = 0, sp = 0, fc = 0, now = 0, was = 0, two = 0, sel = 0, hd = 0, a = 0, b = 0, c = 0, q = 0;
function get(cx, cy) { if (cx < 16) return (m0[cy] & (1 << cx)) !== 0; return (m1[cy] & (1 << (cx - 16))) !== 0; }
function put(cx, cy) { if (cx < 16) m0[cy] = m0[cy] | (1 << cx); else m1[cy] = m1[cy] | (1 << (cx - 16)); }
function cls() { for (j = 0; j < 30; j++) { m0[j] = 0; m1[j] = 0; for (k = 0; k < 32; k++) tile.put(k, j, 0); } }
function waitf(f) { for (q = 0; q < f; q++) vsync(); }
function hud() {
  print(2, 1, "1P"); print(5, 1, win[0]);
  print(11, 1, "ライン たいせん");
  if (two) print(25, 1, "2P"); else print(24, 1, "CPU"); print(28, 1, win[1]);
}
function pressed2() { return strig(0) || strig(1) || ((pad() | pad(1)) & 16) || touch.down() ? 1 : 0; }
function mdraw() { if (sel) { print(6, 16, " "); print(6, 18, "→"); } else { print(6, 16, "→"); print(6, 18, " "); } }
function title() {
  cls();
  print(9, 6, "ライン たいせん");
  print(3, 9, "はしった あとが かべに なる");
  print(3, 10, "さきに ぶつかった ほうが まけ");
  print(8, 16, "1 にん (コンピュータと)");
  print(8, 18, "2 にん (ふたりで)");
  print(5, 22, "じゅうじキーで まがる");
  print(5, 24, "うえ したで えらんで A");
  for (i = 0; i < 6; i++) { tile.put(8 + i, 13, 2); tile.put(23 - i, 13, 3); }
  tile.put(14, 13, 4); tile.put(17, 13, 5);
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
    if (now && was === 0) { if (touch.down()) { t = touch.y(); if (t >= 120 && t < 136) sel = 0; else if (t >= 136 && t < 152) sel = 1; } break; }
    was = now; rnd(2); vsync();
  }
  two = sel; win[0] = 0; win[1] = 0;
}
// ひとつの しょうぶ
function round() {
  cls(); hud();
  for (k = 1; k < 31; k++) { put(k, 3); tile.put(k, 3, 1); put(k, 28); tile.put(k, 28, 1); }
  for (j = 3; j < 29; j++) { put(1, j); tile.put(1, j, 1); put(30, j); tile.put(30, j, 1); }
  px[0] = 6; py[0] = 15; dx[0] = 1; dy[0] = 0; px[1] = 25; py[1] = 16; dx[1] = -1; dy[1] = 0;
  for (p = 0; p < 2; p++) { dead[p] = 0; put(px[p], py[p]); tile.put(px[p], py[p], 4 + p); }
  for (k = 3; k > 0; k--) { print(15, 9, k); beep(200); waitf(40); }
  print(15, 9, " "); beep(100);
  bgm("T156V10L8[O5ARA>C<BAGAE4REGAGEFRFA>C<BAFE4R4EG+B4ARA>C<BAGAE4REGAGEFRFA>C4<B4A4E4A2]0", "T156L8[O3A>A<A>A<A>A<A>A<E>E<E>E<E>E<E>E<F>F<F>F<F>F<F>F<E>E<E>E<E>E<E>E<A>A<A>A<A>A<A>A<E>E<E>E<E>E<E>E<F>F<F>F<F>F<F>F<A>A<A>A<A>A<A>A<]0", "T156V5L8[O4RCRCRCRCRG+RG+RG+RG+RARARARARG+RG+RG+RG+RCRCRCRCRG+RG+RG+RG+RARARARARCRCRCRC]0");
  sp = 7; fc = 0; t = 0;
  while (true) {
    // むきを かえる (うしろには まがれない)
    for (p = 0; p < 2; p++) {
      if (p === 1 && two === 0) { cpu(); continue; }
      if (p === 0) d = stick(0); else d = stick(1);
      a = dx[p]; b = dy[p];
      if (d === 3) { a = 1; b = 0; } else if (d === 7) { a = -1; b = 0; } else if (d === 1) { a = 0; b = -1; } else if (d === 5) { a = 0; b = 1; }
      if (a + dx[p] !== 0 || b + dy[p] !== 0) { nx[p] = a; ny[p] = b; }
      if (t === 0) { nx[p] = dx[p]; ny[p] = dy[p]; }
    }
    t++;
    if (t < sp) { vsync(); continue; }
    t = 0; fc++;
    if (fc === 40) sp = 6; if (fc === 100) sp = 5; if (fc === 180) sp = 4;
    for (p = 0; p < 2; p++) { dx[p] = nx[p]; dy[p] = ny[p]; tile.put(px[p], py[p], 2 + p); px[p] += dx[p]; py[p] += dy[p]; if (get(px[p], py[p])) dead[p] = 1; }
    if (px[0] === px[1] && py[0] === py[1]) { dead[0] = 1; dead[1] = 1; }
    for (p = 0; p < 2; p++) { put(px[p], py[p]); tile.put(px[p], py[p], dead[p] ? 6 : 4 + p); }
    if (dead[0] || dead[1]) break;
    beep(1500);
    vsync();
  }
  bgm.stop(); beep(900); rumble(20); waitf(50);
  if (dead[0] && dead[1]) print(11, 12, " ひきわけ ");
  else if (dead[1]) { win[0]++; print(10, 12, " 1P の かち! "); }
  else { win[1]++; if (two) print(10, 12, " 2P の かち! "); else print(9, 12, " CPU の かち! "); }
  hud();
}
// コンピュータ: まえが ふさがって いたら あいて いる ほうへ。ときどき きまぐれに まがる
function free(cx, cy, ex, ey) { c = 0; for (q = 1; q < 6; q++) { if (get(cx + ex * q, cy + ey * q)) return c; c++; } return c; }
function cpu() {
  if (t !== 0) return;
  a = dx[1]; b = dy[1];
  i = free(px[1], py[1], a, b); j = free(px[1], py[1], b, -a); k = free(px[1], py[1], -b, a);
  if (i < 2 || rnd(24) === 0) {
    if (j > k || (j === k && rnd(2))) { nx[1] = b; ny[1] = -a; if (j < i) { nx[1] = a; ny[1] = b; } }
    else { nx[1] = -b; ny[1] = a; if (k < i) { nx[1] = a; ny[1] = b; } }
  } else { nx[1] = a; ny[1] = b; }
}
title();
while (true) {
  round();
  if (win[0] >= 5 || win[1] >= 5) {
    if (win[0] >= 5) print(8, 14, " 1P が 5 しょう! "); else if (two) print(8, 14, " 2P が 5 しょう! "); else print(8, 14, " CPU が 5 しょう! ");
    bgm("T150V12L8O5CEG>C4R4", "T150L8O3C4G4C4R4", "");
  }
  print(6, 17, " A で つぎの しょうぶ ");
  print(6, 19, " セレクトで さいしょへ ");
  was = 1;
  while (true) {
    k = pad() | pad(1); if (k & 32) { title(); break; }
    now = pressed2(); if (now && was === 0) break; was = now; vsync();
  }
  if (win[0] >= 5 || win[1] >= 5) { win[0] = 0; win[1] = 0; }
}
