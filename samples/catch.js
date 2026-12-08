// ほし キャッチ (アクション): ←→ で うごいて、おちて くる ほしを とる。いわに あたると ライフが へる
sprite.set(1, ["00011000","00111100","01111110","11211211","11111111","01111110","01100110","11000011"]);  // じぶん
sprite.set(2, ["00033000","00033000","33333333","03333330","00333300","03300330","33000033","00000000"]);  // ほし
sprite.set(3, ["00222200","02212220","22222122","22122222","22222212","02221220","00222200","00000000"]);  // いわ
tile.set(1, ["22222222","21212121","11111111","11111111","11011111","11111111","11111011","11111111"]);   // じめん
tile.set(2, ["00000000","00000000","00030000","00000000","00000000","00000000","00000003","00000000"]);   // よぞら
const ox = new Array(6).fill(0);
const oy = new Array(6).fill(0);
const ok = new Array(6).fill(0);
const ow = new Array(6).fill(0);
let x = 120, score = 0, life = 3, t = 0, i = 0, d = 0, over = 0, was = 0, now = 0, sp = 1, inv = 0;
let c = 0;
for (c = 0; c < 32; c++) { tile.put(c, 26, 1); tile.put(c, 27, 1); tile.put(c, 28, 1); tile.put(c, 29, 1); tile.put(c, 5 + (c * 7) % 18, 2); }
function spawn(k) { ox[k] = 8 + rnd(232); oy[k] = 24; ow[k] = rnd(90); ok[k] = 2; if (rnd(10) < 3) ok[k] = 3; }
function hud() { print(2, 1, "てん"); print(5, 1, score); print(20, 1, "ライフ"); print(24, 1, life); }
function reset() { x = 120; score = 0; life = 3; sp = 1; over = 0; inv = 0; for (i = 0; i < 6; i++) spawn(i); print(8, 13, "              "); print(8, 15, "              "); hud(); bgm("T150L8V9O5[C4EG A4G4 F4AF E4C4 D4FA G4E4 C<B>CD E2]0", "T150L4O3[C G F C D G C G]0", ""); }
reset();
while (true) {
  t++;
  now = strig(0) ? 1 : 0;
  if (over) {
    if (now === 1 && was === 0) reset();
    was = now;
    vsync();
    continue;
  }
  was = now;
  d = stick(0);
  if (d === 3 || d === 2 || d === 4) x += 3;
  if (d === 7 || d === 6 || d === 8) x -= 3;
  if (x < 8) x = 8;
  if (x > 240) x = 240;
  if (inv > 0) inv--;
  if (inv % 4 < 2) sprite.put(0, 1, x, 200, 0); else sprite.hide(0);
  sp = 1 + score / 100;
  if (sp > 4) sp = 4;
  for (i = 0; i < 6; i++) {
    if (ow[i] > 0) { ow[i]--; sprite.hide(1 + i); continue; }
    oy[i] += sp;
    if (oy[i] > 206) { spawn(i); continue; }
    if (Math.abs(ox[i] - x) < 8 && Math.abs(oy[i] - 200) < 8) {
      if (ok[i] === 2) { score += 10; beep(90); hud(); }
      else if (inv === 0) { life--; inv = 60; beep(700); hud(); if (life === 0) { over = 1; bgm.stop(); print(8, 13, "ゲーム オーバー"); print(8, 15, "A で もう いちど"); } }
      spawn(i);
      continue;
    }
    sprite.put(1 + i, ok[i], ox[i], oy[i], ok[i] - 1);
  }
  vsync();
}
