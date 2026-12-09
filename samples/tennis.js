// たて テニス (スポーツ): BASIC-HUB の「たてテニス」の 移植。コンピュータと ボールを うちあう、テレビゲームの はじまりの ころの あそび
// さきに 5 てん とった ほうが かち。かちつづけた かず (れんしょう) の さいこうを のこす
// 十字キーの ← → で うごく (はなすと とまる)。ゆびで ひっぱっても うごく。ラケットの はしで うつと ななめに とぶ
// なかの けいさんは もとの BASIC と おなじ 640 × 200 の ざひょう。1 びょうに 18 かい すすむ (もとの WAIT 1 と おなじ)
palette.bg([0x0F, 0x1A, 0x16, 0x30]);
palette.sprite([0x0F, 0x2C, 0x2C, 0x2C, 0x0F, 0x16, 0x16, 0x16, 0x0F, 0x30, 0x30, 0x30, 0x0F, 0x30, 0x30, 0x30]);
sprite.set(1, ["11111111","11111111","11111111","11111111","11111111","00000000","00000000","00000000"]);   // ラケット
sprite.set(2, ["11110000","11110000","11110000","11110000","11110000","00000000","00000000","00000000"]);   // ラケットの はし
sprite.set(3, ["11110000","11110000","11110000","11110000","00000000","00000000","00000000","00000000"]);   // ボール
tile.set(1, ["11111111","00000000","00000000","00000000","00000000","00000000","00000000","00000000"]);   // うえの せん
tile.set(2, ["00000000","00000000","00000000","00000000","00000000","00000000","00000000","11110000"]);   // ネット (てんせん)
let s1 = 0, s2 = 0, x = 285, e = 285, vx = 0, sd = 1, ht = 0, bx = 0, by = 0, dx = 0, dy = 0, lx = 0, ly = 0, n = 0;
let st = 0, wt = 0, ws = 0, hb = 0, fin = 0, acc = 0, lf = 0, ox = 0, oy = 0, px = 0, pe = 0, i = 0, q = 0, now = 0, was = 0;
hb = keep.load("HI");
function hud() { print(1, 1, "あなた   コンピュータ   れんしょう    BEST"); print(5, 1, s1); print(14, 1, s2); print(22, 1, ws); print(30, 1, hb); }
// ラケット: わく s から 4 まい
function racket(s, rx, y) { for (i = 0; i < 4; i++) sprite.put(s + i, i === 3 ? 2 : 1, rx * 2 / 5 + i * 8, y, s / 4); }
function serve() {
  for (i = 0; i < 32; i++) { tile.put(i, 2, 1); tile.put(i, 14, 2); }
  hud();
  bx = 316; by = 103; dx = 3 + rnd(6); if (rnd(2)) dx = -dx;
  dy = sd * 3; lx = bx; ly = by; ox = bx; oy = by; n = 0; st = 0; wt = 12;
}
function hit() {
  n++; i = 3 + n / 4; if (i > 7) i = 7;
  dy = dy > 0 ? -i : i; dx = Math.max(-15, Math.min(15, dx)); beep(186);
}
function point() { st = 2; wt = 10; sprite.hide(8); if (ht > 0) { ht = 0; print(5, 23, "                     "); } }
// 1 かい ぶん すすめる (もとの MAIN の 1 しゅう)
function step() {
  if (st === 0) { wt--; if (wt <= 0) st = 1; return; }
  if (st === 2) { wt--; if (wt <= 0) { if (s1 < 5 && s2 < 5) serve(); else fin = 1; } return; }
  if (ht > 0) { ht--; if (ht === 0) print(5, 23, "                     "); }
  px = x; pe = e; ox = bx; oy = by;
  q = stick(0); vx = 0;
  if (q >= 2 && q <= 4) vx = 16;
  if (q >= 6) vx = -16;
  x += vx;
  if (touch.down()) x = touch.x() * 5 / 2 - 35;
  x = Math.max(0, Math.min(569, x));
  // コンピュータ: ボールが きている ときだけ おいかける
  q = dy > 0 ? 285 : bx - 31;
  e += Math.max(-9, Math.min(9, q - e)); e = Math.max(0, Math.min(569, e));
  bx += dx; by += dy;
  if (bx < 0 || bx > 631) { bx = bx < 0 ? 0 : 631; dx = -dx; beep(373); }
  if (dy > 0 && by >= 186 && ly < 186 && bx + 7 >= x && bx <= x + 69) { by = 185; dx += (bx - x - 31) / 7; hit(); }
  if (dy < 0 && by <= 17 && ly > 17 && bx + 7 >= e && bx <= e + 69) { by = 18; dx += (bx - e - 31) / 9 + rnd(5) - 2; hit(); }
  if (by > 194) { s2++; sd = -1; beep(1000); point(); }
  else if (by < 11) { s1++; sd = 1; beep(124); point(); }
  lx = bx; ly = by;
}
function waitkey() { was = 1; while (true) { now = strig(0) || touch.down() ? 1 : 0; if (now === 1 && was === 0) break; was = now; rnd(2); vsync(); } }
// はじまりの 画面
print(11, 6, "たて テニス");
print(4, 10, "さきに 5 てん とった ほうが かち");
print(3, 14, "じゅうじキーの ひだり みぎで うごく");
print(6, 16, "ゆびで ひっぱっても うごく");
print(6, 22, "A か タップで スタート");
racket(0, 285, 158); sprite.put(8, 3, 150, 142, 2);
waitkey();
while (true) {
  for (i = 0; i < 9; i++) sprite.hide(i);
  for (q = 1; q < 29; q++) print(0, q, "                                ");
  s1 = 0; s2 = 0; x = 285; e = 285; sd = 1; fin = 0; acc = 0;
  ht = 36; print(5, 23, "< ゆびで ひっぱる >");
  serve(); px = x; pe = e; lf = frame();
  while (!fin) {
    q = (frame() - lf) & 255; lf = frame();
    acc += 3 * q;
    while (acc >= 10 && !fin) { acc -= 10; step(); }
    // ひょうじは まえの いちとの あいだを うめて なめらかに
    racket(0, px + (x - px) * acc / 10, 215);
    racket(4, pe + (e - pe) * acc / 10, 21);
    if (st < 2) sprite.put(8, 3, (ox + (bx - ox) * acc / 10) * 2 / 5, 16 + (oy + (by - oy) * acc / 10 - 9) * 11 / 10, 2);
    vsync();
  }
  // おわり
  for (i = 0; i < 9; i++) sprite.hide(i);
  bgm("T150V13L8O5CEG>C4", "", "T150V11L8O4EG>CE4");
  if (s1 === 5) ws++; else ws = 0;
  q = 0; if (ws > hb) { hb = ws; keep.save("HI", hb); q = 1; }
  hud();
  for (i = 9; i < 20; i++) print(4, i, "                        ");
  if (s1 === 5) print(10, 11, "あなたの かち!"); else print(9, 11, "コンピュータの かち");
  print(12, 13, s1); print(14, 13, "たい"); print(17, 13, s2);
  if (q) { print(6, 15, "NEW BEST!"); print(16, 15, ws); print(18, 15, "れんしょう"); }
  print(5, 18, "A か タップで もういちど");
  waitkey();
}
