// はやうち (アクション): 「うて!」が でたら すぐに A。はやく おした ほうが かち。でる まえに おすと まけ
// 1P = ひだり (1P の コントローラー)、2P = みぎ (2P の コントローラー)。1 にんの ときは コンピュータが 2P
palette.bg([0x0F, 0x17, 0x27, 0x30]);
palette.sprite([0x0F, 0x16, 0x27, 0x30, 0x0F, 0x2C, 0x27, 0x30, 0x0F, 0x28, 0x16, 0x30, 0x0F, 0x30, 0x30, 0x30]);
tile.set(1, ["22222222","22222222","22122222","22222222","22222122","22222222","12222222","22222222"]);   // すな
tile.set(2, ["00000000","00000000","00000000","00000000","00000000","00000000","22000022","22222222"]);   // すなの ふち
// ひと (16 × 24): 1 2 ぼうしと かお、3 4 からだ、5 6 あし、7 8 みぎの うで (おろす・うつ)、9 10 ひだりの うで、11〜13 たおれた
sprite.set(1, ["00000011","00000111","00000111","00000111","00111111","00000222","00000232","00000222"]);
sprite.set(2, ["11000000","11100000","11100000","11100000","11111100","22200000","23200000","22200000"]);
sprite.set(3, ["00000011","00001111","00011111","00011111","00011111","00011111","00033333","00011111"]);
sprite.set(4, ["11000000","11110000","11111000","11111000","11111000","11111000","33333000","11111000"]);
sprite.set(5, ["00000111","00000111","00000110","00000110","00000110","00000110","00000110","00003330"]);
sprite.set(6, ["11100000","11100000","01100000","01100000","01100000","01100000","01100000","01110000"]);
sprite.set(7, ["00000000","01100000","01100000","01100000","01100000","02200000","03300000","03300000"]);
sprite.set(8, ["00000000","01111111","01111122","00000333","00000300","00000000","00000000","00000000"]);
sprite.set(9, ["00000000","00000110","00000110","00000110","00000110","00000220","00000330","00000330"]);
sprite.set(10, ["00000000","11111110","22111110","33300000","00300000","00000000","00000000","00000000"]);
sprite.set(11, ["00000000","00000000","00222011","02232211","02222211","00222011","00000000","00000000"]);
sprite.set(12, ["00000000","00000000","11111111","11111111","11111111","11111111","00000000","00000000"]);
sprite.set(13, ["00000000","00000000","11111110","00000000","11111110","00000000","00000000","00000000"]);
sprite.set(14, ["00000000","00033000","00333300","03333330","03333330","00333300","00033000","00000000"]);   // ひばな
const xs = [64, 176], pt = [0, 0], win = [0, 0], pf = [0, 0], fb = [0, 0];
let ns = 0, i = 0, j = 0, n = 0, p = 0, t = 0, wt = 0, now = 0, was = 0, two = 0, sel = 0, hd = 0, q = 0, wn = 0, cr = 0, ms = 0, x = 0, y = 0;
function cls() { for (j = 0; j < 30; j++) for (i = 0; i < 32; i++) tile.put(i, j, 0); for (i = 0; i < 20; i++) sprite.hide(i); }
function waitf(f) { for (q = 0; q < f; q++) vsync(); }
// p の ひと。st: 0 たつ 1 うつ 2 たおれる
function fig(p, st) {
  let s = p * 8; x = xs[p]; y = 135;
  for (i = 0; i < 8; i++) sprite.hide(s + i);
  if (st === 2) { y = 159; if (p === 0) { sprite.put(s, 11, x - 8, y, p); sprite.put(s + 1, 12, x, y, p); sprite.put(s + 2, 13, x + 8, y, p); } else { sprite.put(s, 13, x, y, p); sprite.put(s + 1, 12, x + 8, y, p); sprite.put(s + 2, 11, x + 16, y, p); } return; }
  sprite.put(s, 1, x, y, p); sprite.put(s + 1, 2, x + 8, y, p); sprite.put(s + 2, 3, x, y + 8, p); sprite.put(s + 3, 4, x + 8, y + 8, p); sprite.put(s + 4, 5, x, y + 16, p); sprite.put(s + 5, 6, x + 8, y + 16, p);
  if (p === 0) { if (st) { sprite.put(s + 6, 8, x + 12, y + 8, p); sprite.put(s + 7, 14, x + 26, y + 7, 2); } else sprite.put(s + 6, 7, x + 12, y + 8, p); }
  else { if (st) { sprite.put(s + 6, 10, x - 4, y + 8, p); sprite.put(s + 7, 14, x - 18, y + 7, 2); } else sprite.put(s + 6, 9, x - 4, y + 8, p); }
}
function ground() { for (i = 0; i < 32; i++) { tile.put(i, 21, 2); for (j = 22; j < 30; j++) tile.put(i, j, 1); } }
function hud() {
  print(1, 1, "1P"); print(4, 1, pt[0]);
  print(11, 1, "はやうち"); print(17, 1, win[0]); print(19, 1, "-"); print(21, 1, win[1]);
  if (two) print(26, 1, "2P"); else print(25, 1, "CPU"); print(29, 1, pt[1]);
}
function pressed2() { return strig(0) || strig(1) || ((pad() | pad(1)) & 16) || touch.down() ? 1 : 0; }
// ボタンを おした しゅんかん (fb)
function keys() {
  for (p = 0; p < 2; p++) {
    if (p === 0) n = strig(0) || (touch.down() && two === 0) ? 1 : 0; else n = strig(1) ? 1 : 0;
    fb[p] = n && pf[p] === 0 ? 1 : 0; pf[p] = n;
  }
}
function mdraw() { if (sel) { print(5, 12, " "); print(5, 14, "→"); } else { print(5, 12, "→"); print(5, 14, " "); } }
function title() {
  cls(); ground();
  print(11, 4, "はやうち");
  print(3, 7, "「まて ...」の あいだは がまん");
  print(3, 8, "「うて!」で すぐに A");
  print(3, 9, "でる まえに おすと まけ");
  print(3, 10, "さきに 3 かい かつと しょうり");
  print(7, 12, "1 にん (コンピュータと)");
  print(7, 14, "2 にん (ふたりで)");
  fig(0, 0); fig(1, 0);
  bgm("T112V10L8[O5D4EEF4A4G4F4E4C4D4EEF4A4>D2<A4R4A+4A4G4F4E4FFG4E4D4F4E4C+4D2R2]0", "T112L8[O3D4>D4<D4>D4<C4>C4<C4>C4<D4>D4<D4>D4<D4>D4<D4>D4<G4>G4<G4>G4<C4>C4<C4>C4<A4>A4<A4>A4<D4>D4<D4>D4<]0", "T112V5L8[O4RFRFRFRFRERERERERFRFRFRFRFRFRFRFRA+RA+RA+RA+RERERERERC+RC+RC+RC+RFRFRFRF]0");
  ns = 0; if (net.on()) { sel = 1; ns = 1; }
  mdraw(); was = 1;
  while (true) {
    if (net.on() && ns === 0) { ns = 1; sel = 1; mdraw(); }
    n = pad() | pad(1);
    if (n & 8) { if (sel) { sel = 0; mdraw(); beep(300); } }
    else if (n & 4) { if (sel === 0) { sel = 1; mdraw(); beep(300); } }
    if (n & 32) { if (hd === 0) { sel = 1 - sel; mdraw(); beep(300); } hd = 1; } else hd = 0;
    now = pressed2();
    if (now && was === 0) { if (touch.down()) { t = touch.y(); if (t >= 88 && t < 104) sel = 0; else if (t >= 104 && t < 120) sel = 1; } break; }
    was = now; rnd(2); vsync();
  }
  two = sel; win[0] = 0; win[1] = 0; bgm.stop();
}
function msg() { print(4, 6, "                        "); }
// 1 かい しょうぶ
function round() {
  cls(); ground(); hud(); fig(0, 0); fig(1, 0);
  pf[0] = 1; pf[1] = 1; waitf(30);
  print(12, 6, "まて ..."); wt = 100 + rnd(200); t = 0; wn = -1;
  while (t < wt) {
    vsync(); t++; keys();
    if (fb[0] || fb[1]) {
      msg(); beep(800);
      if (fb[0] && fb[1]) { print(5, 6, "ふたりとも はやすぎ!"); return; }
      if (fb[0]) { wn = 1; print(7, 6, "1P が はやすぎ!"); } else { wn = 0; if (two) print(7, 6, "2P が はやすぎ!"); else print(6, 6, "CPU が はやすぎ!"); }
      pt[wn]++; hud(); return;
    }
  }
  msg(); print(12, 6, "う て !"); beep(40); t = 0; cr = 13 + rnd(18);
  while (t < 300) {
    vsync(); t++; keys();
    if (two === 0) fb[1] = t === cr ? 1 : 0;
    if (fb[0] || fb[1]) break;
  }
  msg();
  if (t >= 300) { print(6, 6, "だれも うたなかった"); return; }
  if (fb[0] && fb[1]) { fig(0, 1); fig(1, 1); beep(900); print(8, 6, "あいうち! ひきわけ"); return; }
  wn = fb[0] ? 0 : 1; fig(wn, 1); beep(900); rumble(20); waitf(20); fig(1 - wn, 2); fig(wn, 0);
  pt[wn]++; hud(); ms = t * 16 + (t * 2) / 3;
  if (wn === 0) print(10, 6, "1P の かち!"); else if (two) print(10, 6, "2P の かち!"); else print(9, 6, "CPU の かち!");
  print(9, 8, "はやさ"); print(14, 8, ms); print(19, 8, "ミリびょう");
}
title();
while (true) {
  pt[0] = 0; pt[1] = 0;
  while (pt[0] < 3 && pt[1] < 3) { round(); waitf(150); }
  wn = pt[0] >= 3 ? 0 : 1; win[wn]++; hud();
  if (wn === 0) print(8, 11, " 1P が 3 しょう! "); else if (two) print(8, 11, " 2P が 3 しょう! "); else print(8, 11, " CPU が 3 しょう! ");
  bgm("T150V12L8O5CEG>C4R4", "T150L8O3C4G4C4R4", "");
  print(6, 13, " A で つぎの しょうぶ ");
  print(6, 15, " セレクトで さいしょへ ");
  was = 1;
  while (true) {
    n = pad() | pad(1); if (n & 32) { title(); break; }
    now = pressed2(); if (now && was === 0) break; was = now; vsync();
  }
}
