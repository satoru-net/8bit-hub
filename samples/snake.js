// へびゲーム (アクション): BASIC-HUB の「へびゲーム」の 移植。十字キーか タップで まがる
// えさを たべると のびる。かべや 自分の 体に 当たると おわり。5 つ たべる ごとに 速く なり、かべが ふえる
tile.set(1, ["33333332","31111112","31111112","31111112","31111112","31111112","31111112","22222222"]);   // かべ
tile.set(2, ["00000000","01111110","11111111","11111111","11111111","11111111","01111110","00000000"]);   // からだ
tile.set(3, ["00000000","03333330","33033033","33333333","33333333","33333333","03333330","00000000"]);   // あたま
tile.set(4, ["00011000","00010000","02222200","22222220","22222220","22222220","02222200","00000000"]);   // えさ (りんご)
// マス目: よこ 32 × たて 30。1 行を 16 ビット 2 つ (m0 = 0〜15 列、m1 = 16〜31 列) で もつ。1 = かべ か 体
const m0 = new Array(30).fill(0);
const m1 = new Array(30).fill(0);
// 体の 場所の 列 (x + y * 32)。qa と qb を つないで 254 マス まで
const qa = new Array(127).fill(0);
const qb = new Array(127).fill(0);
let x = 0, y = 0, dx = 1, dy = 0, nx = 0, ny = 0, h = 0, len = 0, grow = 0, score = 0, lv = 1, eat = 0, best = 0;
let fx = 0, fy = 0, i = 0, j = 0, k = 0, d = 0, t = 0, wait = 0, now = 0, was = 0, over = 0, nb = 0, p = 0, wx = 0, wy = 0, tx = 0, ty = 0;
best = keep.load("HI");
function get(cx, cy) { if (cx < 16) return (m0[cy] & (1 << cx)) !== 0; return (m1[cy] & (1 << (cx - 16))) !== 0; }
function put(cx, cy, v) {
  if (cx < 16) { if (v) m0[cy] = m0[cy] | (1 << cx); else m0[cy] = m0[cy] & ((1 << cx) ^ -1); }
  else { if (v) m1[cy] = m1[cy] | (1 << (cx - 16)); else m1[cy] = m1[cy] & ((1 << (cx - 16)) ^ -1); }
}
function qset(n, v) { if (n < 127) qa[n] = v; else qb[n - 127] = v; }
function qget(n) { if (n < 127) return qa[n]; return qb[n - 127]; }
function hud() { print(1, 1, "てん"); print(4, 1, score); print(10, 1, "ながさ"); print(14, 1, len + grow); print(18, 1, "レベル"); print(22, 1, lv); print(25, 1, "HI"); print(28, 1, best); }
function food() {
  fx = 2 + rnd(28); fy = 3 + rnd(25);
  while (get(fx, fy) || (fx === x && fy === y)) { fx = 2 + rnd(28); fy = 3 + rnd(25); }
  tile.put(fx, fy, 4);
}
// レベルが あがると かべが 4 つ ふえる (あたまの ちかくには おかない)
function walls() {
  if (lv > 9) return;
  for (j = 0; j < 4; j++) {
    wx = 3 + rnd(26); wy = 4 + rnd(23);
    while (get(wx, wy) || (wx === fx && wy === fy) || Math.abs(wx - x) + Math.abs(wy - y) < 8) { wx = 3 + rnd(26); wy = 4 + rnd(23); }
    put(wx, wy, 1); tile.put(wx, wy, 1);
  }
}
function clear() { for (j = 0; j < 30; j++) { m0[j] = 0; m1[j] = 0; for (k = 0; k < 32; k++) tile.put(k, j, 0); } }
function start() {
  clear(); over = 0; score = 0; lv = 1; eat = 0; grow = 0; dx = 1; dy = 0;
  for (k = 1; k < 31; k++) { put(k, 2, 1); tile.put(k, 2, 1); put(k, 28, 1); tile.put(k, 28, 1); }
  for (j = 2; j < 29; j++) { put(1, j, 1); tile.put(1, j, 1); put(30, j, 1); tile.put(30, j, 1); }
  for (i = 0; i < 4; i++) { qset(i, 7 + i + 15 * 32); put(7 + i, 15, 1); tile.put(7 + i, 15, 2); }
  h = 3; len = 4; x = 10; y = 15; tile.put(x, y, 3);
  food(); hud();
  bgm("T132V10L8[O5GRBR>D4<B4GABAG4D4ERGR>C4<G4F+4A4D4R4GRBR>D4<B4EF+GAB4G4CEGE>C4<G4F+4D4F+4A4]0",
      "T132L8[O2G4R4>G4R4<G4R4>G4R4<C4R4>C4R4<D4R4>D4R4<G4R4>G4R4<E4R4>E4R4<C4R4>C4R4<D4R4>D4R4]0",
      "T132V7O4L16[GB>D<BGB>D<BGB>D<BGB>D<BGB>D<BGB>D<BGB>D<BGB>D<BCEGECEGECEGECEGEDF+AF+DF+AF+DF+AF+DF+AF+GB>D<BGB>D<BGB>D<BGB>D<BEGBGEGBGEGBGEGBGCEGECEGECEGECEGEDF+AF+DF+AF+DF+AF+DF+AF+]0");
}
// はじまりの 画面
print(10, 9, "へび ゲーム");
print(4, 13, "じゅうじキー か タップで まがる");
print(7, 17, "A か タップで スタート");
for (i = 0; i < 4; i++) tile.put(12 + i, 21, 2);
tile.put(16, 21, 3); tile.put(19, 21, 4);
while (true) { now = strig(0) || touch.down() ? 1 : 0; if (now === 1 && was === 0) break; was = now; rnd(2); vsync(); }
was = 1;
start();
while (true) {
  if (over) {
    now = strig(0) || touch.down() ? 1 : 0;
    if (now === 1 && was === 0) start();
    was = now; vsync(); continue;
  }
  // 1 回に 1 つ だけ むきを かえる (うしろには まがれない)
  d = stick(0); nx = dx; ny = dy;
  if (d === 3) { nx = 1; ny = 0; } else if (d === 7) { nx = -1; ny = 0; } else if (d === 1) { nx = 0; ny = -1; } else if (d === 5) { nx = 0; ny = 1; }
  else if (touch.down()) {
    tx = touch.x() / 8; ty = touch.y() / 8;
    if (dx !== 0) { nx = 0; ny = ty > y ? 1 : (ty < y ? -1 : 0); } else { ny = 0; nx = tx > x ? 1 : (tx < x ? -1 : 0); }
    if (nx === 0 && ny === 0) { nx = dx; ny = dy; }
  }
  if (nx + dx !== 0 || ny + dy !== 0) { if (nx !== dx || ny !== dy) { wait = 0; } dx = nx; dy = ny; }
  t++;
  wait = 9 - lv; if (wait < 3) wait = 3;
  if (t < wait) { vsync(); continue; }
  t = 0;
  tile.put(x, y, 2); x += dx; y += dy;
  // しっぽを けす (たべた あとは のびる)
  if (grow > 0) { grow--; len++; }
  else { p = qget((h - len + 1 + 254) % 254); put(p % 32, p / 32, 0); tile.put(p % 32, p / 32, 0); }
  if (get(x, y) || len > 250) {
    over = 1; bgm.stop(); beep(900); rumble(20);
    if (score > best) { best = score; keep.save("HI", best); nb = 1; } else nb = 0;
    print(9, 12, "              "); print(9, 13, " ゲーム オーバー "); print(9, 14, "              ");
    if (nb) print(11, 15, "NEW BEST!");
    print(5, 17, " A か タップで もういちど "); hud();
    was = 1; vsync(); continue;
  }
  h = (h + 1) % 254; qset(h, x + y * 32); put(x, y, 1); tile.put(x, y, 3);
  if (x === fx && y === fy) {
    score += 10 * lv; grow += 3; eat++; beep(80);
    if (eat % 5 === 0) { lv++; beep(50); walls(); }
    food(); hud();
  }
  vsync();
}
