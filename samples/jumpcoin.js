// ジャンプ コイン (アクション): BASIC-HUB の「ジャンプ コイン」の 移植。はしって ジャンプして、てきを よけながら コインを ぜんぶ とる
// ←→ で はしる (はなすと とまる) / A か B で ジャンプ / タップ: じぶんより ひだり か みぎで はしる、うえで ジャンプ
// 3 つの めんを くりかえし、ステージが すすむと てきが はやく なる。いちばん すすんだ ステージから つづけられる
// 場所の 計算は 元の 640 × 200 の 画面の 単位の まま (左の はしは 見えないので x は 20 から)。よこは 2/5 に ちぢめて 出す、たては 3 行 下げて 出す
palette.bg([0x0F, 0x1A, 0x17, 0x30]);
palette.sprite([0x0F, 0x28, 0x16, 0x30, 0x0F, 0x24, 0x30, 0x0F, 0x0F, 0x28, 0x38, 0x17, 0x0F, 0x16, 0x27, 0x30]);
tile.set(1, ["11111111","11111111","11111111","11111111","22222222","22222222","22222222","00000000"]);   // ゆか
sprite.set(1, ["00111100","00111100","00112100","00112100","00111100","00111100","02222220","02222220"]); // じぶん (うえ)
sprite.set(2, ["02222220","02222220","02222220","02222220","03300330","03300330","03300330","03300330"]); // じぶん (した)
sprite.set(3, ["01111110","01111110","01211210","11233211","11111111","11111111","01111110","01111110"]); // てき
sprite.set(4, ["00111100","01122110","11211211","11211211","11211211","11211211","01122110","00111100"]); // コイン
// めんの データ (元の DATA と 同じ): ゆか (かず, ひだり,みぎ,ぎょう …)
const pl = [6, 0,79,24, 14,34,19, 44,66,19, 4,24,14, 34,54,14, 60,78,9,
            7, 0,79,24, 8,22,19, 30,48,19, 56,74,19, 18,36,14, 46,62,14, 28,52,9,
            8, 0,79,24, 20,40,19, 50,78,19, 4,16,14, 30,48,14, 60,76,14, 14,28,9, 44,62,9];
const po = [0, 19, 41];
// コイン 8 こ (けた, ぎょう)
const co = [30,24,70,24,18,19,32,19,60,19,8,14,44,14,72,9,
            40,24,76,24,10,19,44,19,70,19,20,14,60,14,40,9,
            60,24,38,19,74,19,6,14,40,14,70,14,20,9,56,9];
// てき 3 つ (ひだり, みぎ, ぎょう)
const en = [30,60,24, 46,64,19, 36,52,14,
            34,70,24, 32,46,19, 30,50,9,
            24,74,24, 52,74,19, 32,46,14];
// ゆかの マス目: 1 行を 16 ビット 2 つ (m0 = 0〜15 列、m1 = 16〜31 列)。行は 元の ぎょう
const m0 = new Array(30).fill(0);
const m1 = new Array(30).fill(0);
const cx = new Array(8).fill(0);
const cy = new Array(8).fill(0);
const ca = new Array(8).fill(0);
const ex = new Array(3).fill(0);
const ey = new Array(3).fill(0);
const ev = new Array(3).fill(0);
const e1 = new Array(3).fill(0);
const e2 = new Array(3).fill(0);
let x = 0, y = 0, vx = 0, vy = 0, gr = 0, jp = 0, de = 0, s = 0, m = 3, st = 1, sv = 1, hb = 0, cn = 0, nb = 0, h9 = 0;
let q = 0, w = 0, n = 0, jl = 0, i = 0, j = 0, k = 0, a = 0, b = 0, r = 0, p = 0, d = 0, ld = 0, now = 0, was = 0, aw = 0, an = 0, c8 = 0, tx = 0;
hb = keep.load("HI"); sv = keep.load("ST"); if (sv < 1) sv = 1;
function get(c, row) { if (c < 16) return (m0[row] & (1 << c)) !== 0; return (m1[row] & (1 << (c - 16))) !== 0; }
function put(c, row) { if (c < 16) m0[row] = m0[row] | (1 << c); else m1[row] = m1[row] | (1 << (c - 16)); }
function cls() { for (j = 0; j < 30; j++) { m0[j] = 0; m1[j] = 0; for (k = 0; k < 32; k++) tile.put(k, j, 0); } for (j = 0; j < 13; j++) sprite.hide(j); }
function hud() {
  print(1, 1, "てん      "); print(3, 1, s); print(10, 1, "のこり "); print(13, 1, m);
  print(16, 1, "ステージ   "); print(20, 1, st); print(25, 1, "HI"); print(27, 1, hb);
}
function hint(on) { if (on) print(4, 5, "じぶんの ひだり みぎ うえを タップ"); else print(4, 5, "                           "); }
// A か タップを 「はなして から おした」か
function press() { now = strig(0) || touch.down() ? 1 : 0; k = now === 1 && was === 0 ? 1 : 0; was = now; return k; }
function music() {
  bgm("T160V11L8[O5GBDGB4R4O5>CR<GRE4G4O5F+A>D<AF+4D4O5GRB4>D4<R4O5EGBG>E<BGEO5CEG>C<G4E4O5DF+ARD4>C4O5BAGRG4R4]0",
      "T160L8[O2GR>GR<GR>GG<O2CR>CR<CR>CC<O2DR>DR<DR>DD<O2GR>GR<GR>GG<O2ER>ER<ER>EE<O2CR>CR<CR>CC<O2DR>DR<DR>DD<O2GR>GR<GR>GG<]0",
      "T160V8O4L16[[GB>D<B]4[CEGE]4[DF+AF+]4[GB>D<B]4[EGBG]4[CEGE]4[DF+AF+]4[GB>D<B]4]0");
}
// 元の WAIT 1 (1/18.2 びょう) と 同じ はやさに する: 3,3,4 コマで 1 歩 (1 びょうに 約 18 歩)。まつ 間も A を 見て おく
function wait() {
  q++; if (q > 2) q = 0; n = q === 2 ? 4 : 3;
  for (w = 0; w < n; w++) { vsync(); an = (pad() & 192) ? 1 : 0; if (an === 1 && aw === 0) jl = 1; aw = an; }
}
function drawp() { if (y > -40) { sprite.put(0, 1, x * 2 / 5, y + 24, 0); sprite.put(1, 2, x * 2 / 5, y + 32, 0); } }
// はじまりの 画面
function title() {
  print(9, 8, "ジャンプ コイン");
  print(7, 11, "コインを ぜんぶ とろう!");
  print(5, 14, "←→ で はしる (はなすと とまる)");
  print(5, 16, "A か B で ジャンプ");
  print(3, 20, "じぶんの ひだり みぎ うえを タップ");
  print(8, 24, "A か タップで スタート");
  sprite.put(0, 1, 108, 170, 0); sprite.put(1, 2, 108, 178, 0); sprite.put(2, 4, 128, 172, 2); sprite.put(10, 3, 146, 178, 1);
  was = 1;
  while (true) { if (press()) break; vsync(); }
}
// つづきから / はじめから (ステージ 2 より さきまで すすんだ ときだけ)
function cdraw() {
  if (c8 === 0) { print(6, 13, "→"); print(19, 13, " "); } else { print(6, 13, " "); print(19, 13, "→"); }
}
function cont() {
  c8 = 1; if (sv < 2) return;
  cls(); c8 = 0;
  print(9, 8, "ジャンプ コイン");
  print(7, 13, "つづきから"); print(7, 15, "(ステージ"); print(12, 15, sv); if (sv < 10) print(14, 15, ")"); else print(15, 15, ")");
  print(20, 13, "はじめから");
  print(3, 20, "ひだり みぎ か タップで えらんで A");
  cdraw(); was = 1; ld = stick(0);
  while (true) {
    d = stick(0);
    if (d !== ld) { if (d === 7) { c8 = 0; cdraw(); beep(300); } else if (d === 3) { c8 = 1; cdraw(); beep(300); } }
    ld = d;
    an = strig(0) ? 1 : 0;
    if (an === 1 && aw === 0) break;
    aw = an;
    now = touch.down() ? 1 : 0;
    if (now === 1 && was === 0 && touch.y() >= 88 && touch.y() < 136) { c8 = touch.x() >= 128 ? 1 : 0; cdraw(); beep(200); for (j = 0; j < 13; j++) vsync(); break; }
    was = now;
    vsync();
  }
  aw = 1;
}
// めんを つくる
function setup() {
  if (st > sv) { sv = st; keep.save("ST", sv); }
  cls();
  b = (st - 1) % 3; p = po[b] + 1;
  for (i = 0; i < pl[po[b]]; i++) {
    r = pl[p + 2];
    for (k = pl[p] * 2 / 5; k <= (pl[p + 1] * 8 + 7) / 20; k++) { put(k, r); tile.put(k, r + 3, 1); }
    p += 3;
  }
  for (i = 0; i < 8; i++) { cx[i] = co[b * 16 + i * 2] * 8 + 4; cy[i] = co[b * 16 + i * 2 + 1] * 8 - 16; ca[i] = 1; sprite.put(2 + i, 4, cx[i] * 2 / 5 - 4, cy[i] + 20, 2); }
  cn = 8;
  for (i = 0; i < 3; i++) {
    e1[i] = en[b * 9 + i * 3] * 8; e2[i] = en[b * 9 + i * 3 + 1] * 8 - 8; ex[i] = e1[i] + i * 16; ey[i] = en[b * 9 + i * 3 + 2] * 8 - 10; ev[i] = 2 + st / 2;
    sprite.put(10 + i, 3, ex[i] * 2 / 5, ey[i] + 26, 1);
  }
  hud();
}
// 1 つの めんを あそぶ。クリアで 1、のこりが 0 で 0
function stage() {
  setup();
  while (true) {
    x = 20; y = 176; vx = 0; vy = 0; gr = 1; de = 0; h9 = 55; hint(1); drawp(); ld = 0; aw = 1; jl = 0;
    while (true) {
      wait();
      jp = 0;
      if (h9) { h9--; if (h9 === 0) hint(0); }
      // キー: ←→ で はしる、はなすか ↓ で とまる、A か B で ジャンプ
      d = stick(0);
      if (d >= 2 && d <= 4) vx = 6; else if (d >= 6) vx = -6; else if (d === 5) vx = 0; else if (d === 0 && ld !== 0) vx = 0;
      ld = d;
      jp = jl; jl = 0;
      // タップ: じぶんより うえで ジャンプ、みぎ か ひだりで はしる、じぶんの 所で とまる
      if (touch.down()) {
        if (touch.y() < y + 20) jp = 1;
        tx = touch.x() * 5 / 2;
        if (tx > x + 30) vx = 6; else if (tx < x - 14) vx = -6; else if (jp === 0) vx = 0;
      }
      if (jp && gr) { vy = -15; gr = 0; beep(168); }
      // うごく
      x += vx; if (x < 20) x = 20; else if (x > 623) x = 623;
      vy += 2; if (vy > 8) vy = 8;
      if (vy < 0) { y += vy; gr = 0; }
      else {
        r = (y + 16 + vy) / 8;
        if (y + 16 <= r * 8 && (get(x / 20, r) || get((x + 15) / 20, r))) { y = r * 8 - 16; vy = 0; gr = 1; }
        else { y += vy; gr = 0; }
      }
      drawp();
      // コイン
      for (i = 0; i < 8; i++) {
        if (ca[i] && Math.abs(cx[i] - x - 8) < 14 && Math.abs(cy[i] - y - 8) < 12) {
          ca[i] = 0; cn--; s += 10; sprite.hide(2 + i); beep(63); hud();
        }
      }
      if (cn === 0) {
        print(8, 14, "ステージ クリア!");
        for (j = 1; j <= 30; j++) { beep(27965 / (100 + j * 15)); wait(); }
        st++; s += 50; return 1;
      }
      // てき
      for (i = 0; i < 3; i++) {
        ex[i] += ev[i];
        if (ex[i] < e1[i] || ex[i] > e2[i]) { ev[i] = -ev[i]; ex[i] += ev[i]; }
        sprite.put(10 + i, 3, ex[i] * 2 / 5, ey[i] + 26, 1);
        if (Math.abs(ex[i] - x) < 12 && ey[i] - y < 14 && ey[i] - y > -9) de = 1;
      }
      if (de) break;
    }
    // やられた
    m--; beep(798); rumble(15); hud(); if (h9) hint(0);
    for (j = 1; j <= 15; j++) { wait(); if (j % 2) { sprite.hide(0); sprite.hide(1); } else drawp(); }
    sprite.hide(0); sprite.hide(1);
    if (m === 0) return 0;
  }
}
function over() {
  bgm.stop();
  nb = 0; if (s > hb) { hb = s; nb = 1; keep.save("HI", hb); }
  for (j = 0; j < 13; j++) sprite.hide(j);
  for (j = 9; j <= 20; j++) print(4, j, "                        ");
  print(9, 11, "ゲーム オーバー");
  print(9, 13, "てん"); print(11, 13, s);
  if (nb) print(9, 15, "NEW BEST!");
  print(5, 18, "A か タップで もういちど");
  hud();
  bgm("T150V13L8O5CEG>C4", "", "T150V11L8O4EG>CE4");
  was = 1;
  while (true) { if (press()) break; vsync(); }
}
title();
while (true) {
  s = 0; m = 3; st = 1;
  music();
  cont(); if (c8 === 0) st = sv;
  while (stage()) { }
  over();
}
