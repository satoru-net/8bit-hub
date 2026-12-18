// いろぬり じんとり (アクション): あるいた ゆかが じぶんの いろに なる。60 びょうで たくさん ぬった ほうが かち
// 1P = あか (1P の コントローラー)、2P = みずいろ (2P の コントローラー)。1 にんの ときは コンピュータが 2P。ほしを とると まわりを いっきに ぬる
palette.bg([0x0F, 0x12, 0x16, 0x2C]);
palette.sprite([0x0F, 0x30, 0x16, 0x28, 0x0F, 0x30, 0x2C, 0x28, 0x0F, 0x28, 0x27, 0x30, 0x0F, 0x30, 0x30, 0x30]);
tile.set(1, ["11111111","10000001","10111101","10100101","10100101","10111101","10000001","11111111"]);   // かべ
tile.set(2, ["22222220","22222220","22222220","22222220","22222220","22222220","22222220","00000000"]);   // 1P の いろ
tile.set(3, ["33333330","33333330","33333330","33333330","33333330","33333330","33333330","00000000"]);   // 2P の いろ
// こま (スプライト): 1 = 1P と 2P の かお、2 = ほし
sprite.set(1, ["01111110","12222221","12122121","12222221","12111121","12211221","12222221","01111110"]);
sprite.set(2, ["00011000","00011000","11111111","01111110","00111100","01100110","11000011","00000000"]);
// ぬった ます: 行ごとに 16 ビット 2 つ。a = 1P、b = 2P
const a0 = new Array(30).fill(0), a1 = new Array(30).fill(0), b0 = new Array(30).fill(0), b1 = new Array(30).fill(0);
const px = [0, 0], py = [0, 0], mc = [0, 0], cnt = [0, 0], win = [0, 0], cd = [0, 0];
const ddx = [0, 1, 0, -1], ddy = [-1, 0, 1, 0];
let ns = 0, i = 0, j = 0, k = 0, p = 0, d = 0, t = 0, tm = 0, fc = 0, now = 0, was = 0, two = 0, sel = 0, hd = 0, nx = 0, ny = 0, q = 0, sx = 0, sy = 0, it = 0, m = 0, e = 0;
function bit(cx) { if (cx < 16) return 1 << cx; return 1 << (cx - 16); }
function own(cx, cy) {   // 0 なし 1 1P 2 2P
  if (cx < 16) { if (a0[cy] & bit(cx)) return 1; if (b0[cy] & bit(cx)) return 2; return 0; }
  if (a1[cy] & bit(cx)) return 1; if (b1[cy] & bit(cx)) return 2; return 0;
}
function paint(cx, cy) {
  if (cx < 2 || cx > 29 || cy < 4 || cy > 27) return;
  m = own(cx, cy); if (m === p + 1) return;
  if (m) cnt[m - 1]--;
  cnt[p]++; e = bit(cx);
  if (cx < 16) { if (p === 0) { a0[cy] = a0[cy] | e; b0[cy] = b0[cy] & (e ^ -1); } else { b0[cy] = b0[cy] | e; a0[cy] = a0[cy] & (e ^ -1); } }
  else { if (p === 0) { a1[cy] = a1[cy] | e; b1[cy] = b1[cy] & (e ^ -1); } else { b1[cy] = b1[cy] | e; a1[cy] = a1[cy] & (e ^ -1); } }
  tile.put(cx, cy, 2 + p);
}
function cls() { for (j = 0; j < 30; j++) { a0[j] = 0; a1[j] = 0; b0[j] = 0; b1[j] = 0; for (k = 0; k < 32; k++) tile.put(k, j, 0); } }
function waitf(f) { for (q = 0; q < f; q++) vsync(); }
function hud() {
  print(1, 1, "1P"); print(4, 1, "   "); print(4, 1, cnt[0]);
  print(12, 1, "のこり"); print(17, 1, "  "); print(17, 1, (tm + 59) / 60);
  if (two) print(23, 1, "2P"); else print(22, 1, "CPU"); print(26, 1, "   "); print(26, 1, cnt[1]);
  print(1, 29, "かち"); print(4, 29, win[0]); print(24, 29, "かち"); print(27, 29, win[1]);
}
function me(n) { sprite.put(n, 1, px[n] * 8, py[n] * 8 - 1, n); }
function pressed2() { return strig(0) || strig(1) || ((pad() | pad(1)) & 16) || touch.down() ? 1 : 0; }
function mdraw() { if (sel) { print(5, 16, " "); print(5, 18, "→"); } else { print(5, 16, "→"); print(5, 18, " "); } }
function title() {
  cls(); sprite.hide(0); sprite.hide(1); sprite.hide(2);
  print(8, 5, "いろぬり じんとり");
  print(2, 8, "あるいた ゆかが じぶんの いろに");
  print(2, 9, "あいての いろも ぬりかえ られる");
  print(2, 10, "ほしを とると まわりを いっきに");
  print(2, 11, "60 びょうで おおい ほうが かち");
  print(7, 16, "1 にん (コンピュータと)");
  print(7, 18, "2 にん (ふたりで)");
  print(4, 22, "うえ したで えらんで A");
  for (i = 0; i < 5; i++) { tile.put(9 + i, 13, 2); tile.put(18 + i, 13, 3); }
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
// ほしを おく
function star() {
  sx = 3 + rnd(26); sy = 5 + rnd(22);
  while ((sx === px[0] && sy === py[0]) || (sx === px[1] && sy === py[1])) { sx = 3 + rnd(26); sy = 5 + rnd(22); }
  it = 1; sprite.put(2, 2, sx * 8, sy * 8 - 1, 2);
}
function boom() {
  it = 0; sprite.hide(2); beep(60);
  for (j = sy - 2; j <= sy + 2; j++) for (i = sx - 3; i <= sx + 3; i++) paint(i, j);
}
function round() {
  cls(); cnt[0] = 0; cnt[1] = 0; it = 0; sprite.hide(2);
  for (k = 1; k < 31; k++) { tile.put(k, 3, 1); tile.put(k, 28, 1); }
  for (j = 3; j < 29; j++) { tile.put(1, j, 1); tile.put(30, j, 1); }
  px[0] = 5; py[0] = 15; px[1] = 26; py[1] = 16; cd[1] = 3;
  for (p = 0; p < 2; p++) { mc[p] = 5; paint(px[p], py[p]); me(p); }
  tm = 3600; hud();
  for (k = 3; k > 0; k--) { print(15, 9, k); beep(200); waitf(40); }
  print(15, 9, " "); beep(100); fc = 0;
  while (tm > 0) {
    for (p = 0; p < 2; p++) {
      d = -1;
      if (p === 1 && two === 0) { d = cpu(); }
      else { if (p === 0) k = stick(0); else k = stick(1); if (k === 1) d = 0; else if (k === 3) d = 1; else if (k === 5) d = 2; else if (k === 7) d = 3; }
      if (d < 0) { mc[p] = 5; continue; }
      mc[p]++; if (mc[p] < (p === 1 && two === 0 ? 8 : 6)) continue;
      mc[p] = 0; nx = px[p] + ddx[d]; ny = py[p] + ddy[d];
      if (nx < 2 || nx > 29 || ny < 4 || ny > 27) continue;
      if (nx === px[1 - p] && ny === py[1 - p]) continue;
      px[p] = nx; py[p] = ny; me(p);
      if (it && nx === sx && ny === sy) boom(); else paint(nx, ny);
    }
    tm--; fc++;
    if (fc % 15 === 0) hud();
    if (it === 0 && fc % 240 === 120) star();
    vsync();
  }
  hud(); beep(900); rumble(20); waitf(50);
  if (cnt[0] === cnt[1]) print(11, 12, " ひきわけ ");
  else if (cnt[0] > cnt[1]) { win[0]++; print(10, 12, " 1P の かち! "); }
  else { win[1]++; if (two) print(10, 12, " 2P の かち! "); else print(9, 12, " CPU の かち! "); }
  hud();
}
// コンピュータ: じぶんの いろで ない ほうへ すすむ。ときどき ほしを ねらう
function cpu() {
  if (mc[1] !== 7) return cd[1];
  e = cd[1];
  if (it && rnd(3) === 0) { if (sx > px[1]) e = 1; else if (sx < px[1]) e = 3; else if (sy > py[1]) e = 2; else e = 0; }
  nx = px[1] + ddx[e]; ny = py[1] + ddy[e];
  if (nx < 2 || nx > 29 || ny < 4 || ny > 27 || own(nx, ny) === 2 || rnd(10) === 0) {
    for (q = 0; q < 4; q++) {
      i = (e + 1 + rnd(3)) % 4; nx = px[1] + ddx[i]; ny = py[1] + ddy[i];
      if (nx >= 2 && nx <= 29 && ny >= 4 && ny <= 27 && own(nx, ny) !== 2) { e = i; break; }
    }
    if (q === 4) { i = rnd(4); nx = px[1] + ddx[i]; ny = py[1] + ddy[i]; if (nx >= 2 && nx <= 29 && ny >= 4 && ny <= 27) e = i; }
  }
  cd[1] = e; return e;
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
