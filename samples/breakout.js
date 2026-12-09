// ブロックくずし (アクション): BASIC-HUB の「ブロックくずし」の 移植。ボールを はね返して ブロックを ぜんぶ こわす
// 白い ブロックは 2 回 当てる。きいろの アイテムを とると ラケットが ながく なる。ステージは 4 しゅるいの ならびを くり返し、だんだん 速く なる
palette.bg([0x0F, 0x27, 0x2C, 0x30]);
palette.sprite([0x0F, 0x2C, 0x1C, 0x30, 0x0F, 0x28, 0x16, 0x30, 0x0F, 0x30, 0x10, 0x30, 0x0F, 0x28, 0x16, 0x30]);
tile.set(1, ["33333333","11111111","00000000","00000000","00000000","00000000","00000000","00000000"]);   // うえの せん
tile.set(2, ["00000110","00000130","00000130","00000110","00000130","00000130","00000110","00000130"]);   // ひだりの かべ
tile.set(3, ["01100000","03100000","03100000","01100000","03100000","03100000","01100000","03100000"]);   // みぎの かべ
// ブロック: 10 + しゅるい * 2 (+0 = ひだり・まんなか、+1 = みぎ はし)。しゅるい 0 = 白 (2 回)、1〜6 = 1〜6 だん目
tile.set(10, ["33333333","33333333","33333333","33333333","33333333","33333333","22222222","00000000"]);
tile.set(11, ["33333330","33333330","33333330","33333330","33333330","33333330","22222220","00000000"]);
tile.set(12, ["11111111","11111111","11111111","11111111","11111111","11111111","11111111","00000000"]);
tile.set(13, ["11111110","11111110","11111110","11111110","11111110","11111110","11111110","00000000"]);
tile.set(14, ["33333333","11111111","11111111","11111111","11111111","11111111","11111111","00000000"]);
tile.set(15, ["33333330","11111110","11111110","11111110","11111110","11111110","11111110","00000000"]);
tile.set(16, ["11111111","22222222","11111111","22222222","11111111","22222222","11111111","00000000"]);
tile.set(17, ["11111110","22222220","11111110","22222220","11111110","22222220","11111110","00000000"]);
tile.set(18, ["33333333","22222222","22222222","22222222","22222222","22222222","22222222","00000000"]);
tile.set(19, ["33333330","22222220","22222220","22222220","22222220","22222220","22222220","00000000"]);
tile.set(20, ["22222222","22222222","22222222","22222222","22222222","22222222","22222222","00000000"]);
tile.set(21, ["22222220","22222220","22222220","22222220","22222220","22222220","22222220","00000000"]);
tile.set(22, ["22222222","21212121","22222222","12121212","22222222","21212121","22222222","00000000"]);
tile.set(23, ["22222220","21212120","22222220","12121210","22222220","21212120","22222220","00000000"]);
sprite.set(1, ["01111111","13333333","11111111","22222222","02222222","00000000","00000000","00000000"]);  // ラケット ひだり
sprite.set(2, ["11111111","33333333","11111111","22222222","22222222","00000000","00000000","00000000"]);  // ラケット まんなか
sprite.set(3, ["11111110","33333331","11111111","22222222","22222220","00000000","00000000","00000000"]);  // ラケット みぎ
sprite.set(4, ["01100000","11110000","11110000","01100000","00000000","00000000","00000000","00000000"]);  // ボール
sprite.set(5, ["00111111","01111111","11111111","11122222","11111111","01111111","00111111","00000000"]);  // アイテム ひだり
sprite.set(6, ["11110000","11111000","11111100","22111100","11111100","11111000","11110000","00000000"]);  // アイテム みぎ
// ブロックの ばめん (よこ 10 × たて 6、b[r * 10 + c])。0 なし、1 ふつう、2 白
const b = new Array(60).fill(0);
const snd = [104, 116, 131, 150, 177, 214];   // ブロックの 音 (上の だんほど 高い)
let s = 0, m = 3, lv = 1, hb = 0, sv = 1, n = 0, nb = 0, sel = 0;
let px = 112, pw = 24, bx = 0, by = 0, dx = 0, dy = 0, ox = 0, oy = 0, wt = 1, ix = 0, iy = 0, hf = 0;
let i = 0, j = 0, k = 0, c = 0, r = 0, d = 0, t = 0, now = 0, was = 1, x = 0, y = 0;
hb = keep.load("HI");
sv = keep.load("ST");
if (sv < 1) sv = 1;
// A・B・スタート か タッチを はなしてから おしたら 1
function pressed() {
  now = strig(0) || touch.down() || (pad() & 0xD0) ? 1 : 0;
  t = now === 1 && was === 0 ? 1 : 0;
  was = now;
  return t;
}
function waitPress() { while (!pressed()) { rnd(2); vsync(); } }
function cls() { for (y = 0; y < 30; y++) for (x = 0; x < 32; x++) tile.put(x, y, 0); for (i = 0; i < 8; i++) sprite.hide(i); }
function hud() {
  print(1, 1, "てん"); print(3, 1, s);
  print(21, 1, "BEST"); print(25, 1, hb);
  print(1, 2, "のこり"); print(4, 2, m);
  print(9, 2, "ステージ"); print(13, 2, lv);
}
function drawb(c, r) {
  let v = b[r * 10 + c], q = 0, tx = 1 + c * 3, ty = 5 + r;
  if (v === 2) q = 10; else if (v === 1) q = 12 + r * 2;
  if (q) { tile.put(tx, ty, q); tile.put(tx + 1, ty, q); tile.put(tx + 2, ty, q + 1); }
  else { tile.put(tx, ty, 0); tile.put(tx + 1, ty, 0); tile.put(tx + 2, ty, 0); }
}
function paddle() {
  sprite.put(0, 1, px, 212, 0);
  let q = 0;
  for (q = 1; q < 4; q++) { if (q * 8 < pw - 8) sprite.put(q, 2, px + q * 8, 212, 0); else sprite.hide(q); }
  sprite.put(4, 3, px + pw - 8, 212, 0);
}
// ゆびで ひっぱる の 目じるし (ラケットの 上)
function hint(on) {
  x = (px + pw / 2) / 8 - 5;
  if (x < 1) x = 1;
  if (x > 19) x = 19;
  if (on) print(x, 24, "← ゆびで ひっぱる →"); else print(x, 24, "            ");
}
function bgm1() {
  bgm("T144V11L8[O5A4>C8<A8E4A4O5F4A8>C8<A4F4O5G4B8>D8<B4G4O5>C2<G4E4O5A8B8>C8D8E4C4O5<A4F8A8>C4<A4O5B4G8B8>D4<B4O5G+4B4E4R4]0",
      "T144V13L8[O3AR>AR<AR>AA<O3FR>FR<FR>FF<O3GR>GR<GR>GG<O3CR>CR<CR>CC<O3AR>AR<AR>AA<O3FR>FR<FR>FF<O3GR>GR<GR>GG<O3ER>ER<ER>EE<]0",
      "T144V5O4L16[[A>CEC<]4[FA>C<A]4[GB>D<B]4[CEGE]4[A>CEC<]4[FA>C<A]4[GB>D<B]4[EG+BG+]4]0");
}
// ボールの 4 つの かどが ブロックに あたったか (あたった ブロックは へらす)
function chk() {
  hf = 0;
  x = bx >> 4; y = by >> 4;
  if (y > 87) return;
  for (j = 0; j < 4; j++) {
    r = y + (j >> 1) * 3 - 40;
    if (r < 0 || r > 47) continue;
    r = r >> 3; c = (x + (j & 1) * 3 - 8) / 24;
    if (b[r * 10 + c] === 0) continue;
    hf = 1; b[r * 10 + c]--; drawb(c, r); beep(snd[r]);
    if (b[r * 10 + c]) continue;
    n--; s += 10 * (6 - r); hud();
    if (iy === 0 && pw === 24 && rnd(100) < 12) { ix = 13 + c * 24; iy = 41 + r * 8; }
    x = bx >> 4;
  }
}
// はじまりの 画面
function title() {
  cls();
  for (c = 0; c < 10; c++) { b[c] = 1; drawb(c, 0); }
  print(9, 9, "ブロック くずし");
  print(5, 13, "← → か ゆびで うごかす");
  print(6, 17, "A か タップで スタート");
  px = 116; pw = 24; paddle(); hint(1);
  waitPress();
}
// つづきから か はじめから (ステージ 2 まで いった ことが あるとき)
function cdraw() {
  if (sel === 0) { print(4, 10, "↓"); print(20, 10, " "); }
  else { print(4, 10, " "); print(20, 10, "↓"); }
}
function cont() {
  lv = 1;
  if (sv < 2) return;
  cls(); sel = 0;
  print(9, 6, "ブロック くずし");
  print(2, 12, "つづきから"); print(1, 14, "(ステージ"); print(6, 14, sv); print(9, 14, ")");
  print(18, 12, "はじめから");
  print(2, 20, "タップ か ← → で えらんで A");
  cdraw();
  while (true) {
    d = stick(0);
    if ((d === 7 || d === 1) && sel === 1) { sel = 0; beep(300); cdraw(); }
    if (d === 3 && sel === 0) { sel = 1; beep(300); cdraw(); }
    if (pressed()) {
      if (touch.down()) { sel = touch.x() >= 128 ? 1 : 0; cdraw(); for (i = 0; i < 15; i++) vsync(); }
      break;
    }
    vsync();
  }
  beep(200);
  if (sel === 0) lv = sv;
}
// ステージを つくる
function stage() {
  if (lv > sv) { sv = lv; keep.save("ST", sv); }
  cls(); bgm1(); n = 0;
  for (x = 0; x < 32; x++) tile.put(x, 3, 1);
  for (y = 4; y < 30; y++) { tile.put(0, y, 2); tile.put(31, y, 3); }
  for (r = 0; r < 6; r++) for (c = 0; c < 10; c++) {
    k = r === 0 ? 2 : 1;
    if (lv % 4 === 2 && (r + c) % 2) k = 0;
    if (lv % 4 === 3 && (c === 2 || c === 7)) k = 0;
    if (lv % 4 === 0) { if (Math.abs(c * 2 - 9) > r * 2 + 1) k = 0; else if (r === 5) k = 2; }
    b[r * 10 + c] = k;
    if (k) { n++; drawb(c, r); }
  }
  px = 116;
}
// うつ まえ: ボールは ラケットに くっついている
function serve() {
  hud(); wt = 1; iy = 0; pw = 24; sprite.hide(6); sprite.hide(7);
  if (px > 224) px = 224;
  print(8, 19, "A か タップで うつ");
  hint(1);
}
// 1 コマ ぶん うごかす。0 つづく、1 ミス、2 クリア
function step() {
  // ラケット (十字キー か ゆびで ひっぱる)
  d = stick(0);
  if (d === 3 || d === 2 || d === 4) px += 2 + (frame() & 1);
  if (d === 7 || d === 6 || d === 8) px -= 2 + (frame() & 1);
  if (touch.down()) px = touch.x() - pw / 2;
  if (px < 8) px = 8;
  if (px > 248 - pw) px = 248 - pw;
  paddle();
  if (wt) {
    bx = (px + pw / 2 - 2) << 4; by = 207 << 4;
    sprite.put(5, 4, bx >> 4, by >> 4, 2);
    if (pressed()) {
      wt = 0; hint(0); print(8, 19, "                ");
      dx = 3; dy = -3 - lv / 4; if (dy < -5) dy = -5;
    }
    return 0;
  }
  was = 1;
  // よこに うごかす
  ox = bx; bx += dx * 4;
  if ((bx >> 4) < 8 || (bx >> 4) > 244) { dx = -dx; bx = ox; beep(253); }
  chk(); if (hf) { bx = ox; dx = -dx; }
  // たてに うごかす
  oy = by; by += dy * 10;
  if ((by >> 4) < 32) { by = 32 << 4; dy = -dy; beep(253); }
  chk(); if (hf) { by = oy; dy = -dy; }
  // ラケットに あたる (はしに あたるほど ななめに とぶ)
  x = bx >> 4; y = by >> 4;
  if (dy > 0 && y > 208 && y < 218 && x + 3 >= px && x < px + pw) {
    by = 208 << 4; dy = -dy;
    t = x + 2 - px - pw / 2;
    dx = Math.abs(t) * 12 / pw; if (t < 0) dx = -dx;
    if (dx === 0) dx = 1;
    beep(168);
  }
  if (y > 226) { sprite.hide(5); return 1; }
  sprite.put(5, 4, bx >> 4, by >> 4, 2);
  if (n === 0) return 2;
  // おちて くる アイテム (ラケットが ながく なる)
  if (iy) {
    iy++;
    if (iy > 222) { iy = 0; sprite.hide(6); sprite.hide(7); return 0; }
    sprite.put(6, 5, ix, iy, 1); sprite.put(7, 6, ix + 8, iy, 1);
    if (iy >= 206 && ix + 13 >= px && ix <= px + pw) {
      iy = 0; sprite.hide(6); sprite.hide(7);
      s += 50; pw = 40; if (px > 248 - pw) px = 248 - pw;
      beep(84); hud();
    }
  }
  return 0;
}
function over() {
  bgm.stop(); sprite.hide(5); sprite.hide(6); sprite.hide(7);
  nb = 0;
  if (s > hb) { hb = s; nb = 1; keep.save("HI", hb); }
  hud();
  for (y = 9; y < 19; y++) for (x = 4; x < 28; x++) tile.put(x, y, 0);
  print(9, 10, "ゲーム オーバー");
  print(9, 12, "てん"); print(11, 12, s);
  if (nb) print(9, 14, "NEW BEST!");
  print(4, 17, "A か タップで もういちど");
  bgm("T150V13L8O5CEG>C4", "T150V11L8O4EG>CE4", "");
  was = 1;
  waitPress();
}
title();
while (true) {
  s = 0; m = 3;
  cont();
  while (true) {
    stage();
    serve();
    k = 0;
    while (true) {
      k = step();
      vsync();
      if (k === 1) {
        m--; beep(1000); rumble(10);
        for (i = 0; i < 40; i++) { paddle(); vsync(); }
        sprite.hide(6); sprite.hide(7);
        if (m > 0) { serve(); continue; }
        break;
      }
      if (k === 2) break;
    }
    if (k === 1) break;
    // ステージ クリア
    bgm.stop(); s += 100 * lv; hud(); sprite.hide(5); sprite.hide(6); sprite.hide(7);
    print(8, 15, "ステージ クリア!");
    bgm("T160V13L8O5CEG>C4<G>C2", "T160V11L8O4EG>CE4CE2", "");
    for (i = 0; i < 120; i++) vsync();
    lv++;
  }
  over();
}
