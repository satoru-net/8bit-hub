// スターシューター (シューティング): BASIC-HUB の「スターシューター」の 移植。十字キーか タップで うごく。たまは じどう
// てきを 12 き たおすと ボスが くる。ボスを たおすと レベルが あがって、てきが はやく なる。のこり 3 き
// うごきは もとの WAIT 1 (1/18.2 びょう) と おなじ はやさ: 3・3・4 コマに 1 回 (1 びょう 18 回)
palette.bg([0x0F, 0x12, 0x28, 0x30, 0x0F, 0x12, 0x28, 0x30, 0x0F, 0x12, 0x28, 0x30, 0x0F, 0x12, 0x28, 0x30]);
palette.sprite([0x0F, 0x30, 0x2C, 0x12, 0x0F, 0x16, 0x28, 0x30, 0x0F, 0x1A, 0x30, 0x28, 0x0F, 0x14, 0x28, 0x30]);
// じぶん (16 × 8 を 2 まい)
sprite.set(1, ["00000001","00000001","00000011","00002223","00022223","02222222","22222222","22222000"]);
sprite.set(2, ["10000000","10000000","11000000","32220000","32222000","22222220","22222222","00022222"]);
// あかい てき
sprite.set(3, ["00111111","11111111","11122111","11122111","00111111","00011000","00110000","00000000"]);
sprite.set(4, ["11111100","11111111","11122111","11122111","11111100","00011000","00001100","00000000"]);
// みどりの てき (くねくね うごく)
sprite.set(5, ["00000111","00000111","01111111","11111122","11111122","01111111","00000111","00000111"]);
sprite.set(6, ["11100000","11100000","11111110","22111111","22111111","11111110","11100000","11100000"]);
// じぶんの たま / てきの たま / ほし 2 しゅるい / ばくはつ 2 まい
sprite.set(7, ["00022000","00022000","00022000","00022000","00022000","00022000","00000000","00000000"]);
sprite.set(8, ["00000000","00000000","00111100","00111100","00111100","00111100","00000000","00000000"]);
sprite.set(9, ["00020000","00000000","00000000","00000000","00000000","00000000","00000000","00000000"]);
sprite.set(18, ["00010000","00000000","00000000","00000000","00000000","00000000","00000000","00000000"]);
sprite.set(19, ["00000000","00000000","00233200","00333300","00333300","00233200","00000000","00000000"]);
sprite.set(20, ["20010002","02000020","00100100","10000001","10000001","00100100","02000020","20010002"]);
// ボス (32 × 16 を 8 まい)
sprite.set(10, ["00000011","00000011","00000011","00000011","11111111","11111111","11111111","11111111"]);
sprite.set(11, ["11111111","11111111","11111111","11111111","22221111","22221111","22221111","11111111"]);
sprite.set(12, ["11111111","11111111","11111111","11111111","11112222","11112222","11112222","11111111"]);
sprite.set(13, ["11000000","11000000","11000000","11000000","11111111","11111111","11111111","11111111"]);
sprite.set(14, ["11111111","11111111","00111111","00111111","00111111","00111111","00111100","00000000"]);
sprite.set(15, ["11111111","11111111","11113333","11113333","11113333","11111111","00000000","00000000"]);
sprite.set(16, ["11111111","11111111","33331111","33331111","33331111","11111111","00000000","00000000"]);
sprite.set(17, ["11111111","11111111","11111100","11111100","11111100","11111100","00111100","00000000"]);
// やじるし (ゆびで ひっぱる の ヒント)
tile.set(1, ["00000020","00000220","00002220","22222222","22222222","00002220","00000220","00000020"]);
tile.set(2, ["02000000","02200000","02220000","22222222","22222222","02220000","02200000","02000000"]);
tile.set(3, ["00000000","00000000","00000000","22222222","22222222","00000000","00000000","00000000"]);
// わく の 番号: 0-1 じぶん、2-5 たま、6-9 てきの たま、10-19 てき、20-27 ボス、28 ばくはつ、40-51 ほし
const bx = new Array(4).fill(0);
const by = new Array(4).fill(0);
const ba = new Array(4).fill(0);
const ex = new Array(5).fill(0);
const ey = new Array(5).fill(0);
const ea = new Array(5).fill(0);
const ek = new Array(5).fill(0);
const sx = new Array(4).fill(0);
const sy = new Array(4).fill(0);
const sa = new Array(4).fill(0);
const ew = new Array(5).fill(0);
const hx = new Array(9).fill(0);
const hy = new Array(9).fill(0);
const hv = [1, 3, 5, 1, 3, 5, 1, 3, 5];
const hp = [9, 9, 18, 9, 9, 18, 9, 9, 18];
const hc = [2, 0, 3, 2, 0, 3, 2, 0, 3];
// くねくねの はば (サイン の かわり)
const sn = [0, 1, 1, 2, 3, 3, 3, 4, 4, 4, 3, 3, 3, 2, 1, 1, 0, -1, -1, -2, -3, -3, -3, -4, -4, -4, -3, -3, -3, -2, -1, -1];
let fs = 0, ph = 0, x = 120, es = 2, e0 = 0, e1 = 0, f4 = 0, f9 = 0, k = 0, d = 0, s = 0, m = 3, lv = 1, kl = 0, bh = 0, t = 0, iv = 0, xt = 0, xx = 0, xy = 0;
let w = 0, qx = 0, qv = 0, sp = 0, ns = 0, h9 = 0, hb = 0, i = 0, j = 0, n = 0, wx = 0, wy = 0, now = 0, was = 0, over = 0, nb = 0;
const py = 208;
hb = keep.load("HI");
for (i = 0; i < 9; i++) { hx[i] = rnd(256); hy[i] = 16 + rnd(200); }
function hint(on) {
  if (on) { tile.put(8, 26, 1); tile.put(9, 26, 3); tile.put(22, 26, 3); tile.put(23, 26, 2); print(9, 24, "ゆびで ひっぱる"); }
  else { tile.put(8, 26, 0); tile.put(9, 26, 0); tile.put(22, 26, 0); tile.put(23, 26, 0); print(9, 24, "               "); }
}
function hud() {
  print(1, 1, "てん"); print(3, 1, "      "); print(3, 1, s);
  print(10, 1, "のこり"); print(13, 1, m);
  print(16, 1, "レベル"); print(19, 1, lv);
  print(23, 1, "HI"); print(25, 1, hb);
  if (bh) print(1, 2, "ボス!"); else print(1, 2, "    ");
}
// 3 か 4 コマ たつまで まつ (WAIT 1 = 1/18.2 びょう の かわり)
function wait2() {
  ph++; if (ph === 3) ph = 0;
  vsync(); while (((frame() - fs) & 255) < (ph === 0 ? 4 : 3)) vsync();
  fs = frame();
}
function hideall() { for (i = 0; i < 29; i++) sprite.hide(i); }
// ほしが ながれる (おそい・ふつう・はやい の 3 しゅるい)
function stars() {
  for (i = 0; i < 9; i++) {
    j = hy[i] + hv[i];
    if (j > 216) { j = 16; hx[i] = rnd(256); }
    hy[i] = j;
    sprite.put(40 + i, hp[i], hx[i], j, hc[i]);
  }
}
function eshot() {
  for (let q = 0; q < 4; q++) { if (sa[q] === 0) { sa[q] = 1; sx[q] = wx; sy[q] = wy; return; } }
}
function damage() {
  if (iv > 0) return;
  m--; iv = 30; beep(466); rumble(10); hud();
}
function boom(ax, ay) { xx = ax; xy = ay; xt = 5; }
function start() {
  s = 0; m = 3; lv = 1; es = 2; f4 = 0; kl = 0; x = 120; bh = 0; t = 0; iv = 0; xt = 0; sp = 0; ns = 0; over = 0;
  for (i = 0; i < 4; i++) { ba[i] = 0; sa[i] = 0; }
  for (i = 0; i < 5; i++) ea[i] = 0;
  for (i = 9; i < 20; i++) print(4, i, "                        ");
  hideall(); hud(); h9 = 50; hint(1);
  bgm("T150V11L8[O5EG>C<GEGAGO5FA>C<A>DC<AFO5GB>D<BGABGO6C4<GEC4R4O5A>CEC<AB>C<AO5FA>C<AF4A4O5DFGB>D<BGFO5EDEG>C4R4]0",
      "T150L8[O2[C>C<]4[F>F<]4[G>G<]4[C>C<]4[A>A<]4[F>F<]4[G>G<]4[C>C<]4]0",
      "T150V6O4L16[[CEGE]4[FA>C<A]4[GB>D<B]4[CEGE]4[A>CEC<]4[FA>C<A]4[GB>D<B]4[CEGE]4]0");
}
function gameover() {
  over = 1; bgm.stop(); hideall(); hint(0);
  nb = 0; if (s > hb) { hb = s; keep.save("HI", hb); nb = 1; }
  hud();
  for (i = 9; i < 20; i++) print(4, i, "                        ");
  print(9, 11, "ゲーム オーバー");
  print(11, 13, "てん"); print(13, 13, s);
  if (nb) print(11, 15, "NEW BEST!");
  print(5, 17, "A か タップで もういちど");
  bgm("T150V13L8O5CEG>C4", "T150L8O4EG>CE4", "");
  was = 1;
}
// はじまりの 画面
print(8, 8, "スターシューター");
print(4, 11, "じゅうじキー か ゆびで うごかす");
print(9, 13, "たまは じどうで でる");
print(6, 16, "A か タップで スタート");
hint(1);
while (true) {
  sprite.put(0, 1, 120, py, 0); sprite.put(1, 2, 128, py, 0);
  stars();
  now = strig(0) || touch.down() ? 1 : 0; if (now === 1 && was === 0) break; was = now; rnd(2); wait2();
}
for (i = 8; i < 17; i++) print(4, i, "                         ");
was = 1;
start();
while (true) {
  stars();
  if (over) {
    now = strig(0) || touch.down() ? 1 : 0;
    if (now === 1 && was === 0) start();
    was = now; wait2(); continue;
  }
  t++;
  if (h9) { h9--; if (h9 === 0) hint(0); }
  // じぶん: 十字キーで うごく、はなすと とまる。ゆびで ひっぱっても うごく
  d = stick(0);
  if (touch.down()) {
    n = touch.x() - 8 - x; if (n > 11) n = 11; if (n < -11) n = -11; x += n;
  } else if (d === 3 || d === 2 || d === 4) x += 5;
  else if (d === 7 || d === 6 || d === 8) x -= 5;
  if (x < 0) x = 0; if (x > 240) x = 240;
  if (iv > 0) iv--;
  if (iv & 1) { sprite.hide(0); sprite.hide(1); } else { sprite.put(0, 1, x, py, 0); sprite.put(1, 2, x + 8, py, 0); }
  // たま (4 コマに 1 つ じどうで でる)
  f4++;
  if (f4 === 4) { f4 = 0; for (i = 0; i < 4; i++) { if (ba[i] === 0) { ba[i] = 1; bx[i] = x + 4; by[i] = py - 6; break; } } }
  for (i = 0; i < 4; i++) {
    if (ba[i] === 0) continue;
    j = by[i] - 15; by[i] = j;
    if (j < 8) { ba[i] = 0; sprite.hide(2 + i); continue; }
    sprite.put(2 + i, 7, bx[i], j, 1);
  }
  // てきが でてくる (ボスが いる あいだは でない)
  if (bh === 0) {
    sp++;
    if (sp >= 14 - lv) { sp -= 14 - lv; ns++; if (ns === 5) ns = 0; if (ea[ns] === 0) { ea[ns] = 1; ex[ns] = 8 + rnd(232); ey[ns] = 24; ek[ns] = rnd(2); ew[ns] = 0; } }
  }
  // てきの たま: 1 回に 1 き だけ えらんで うつ (どの てきも 1 コマ 1/50 と おなじ)
  k = rnd(50);
  j = 10;
  for (n = 0; n < 5; n++) {
    if (ea[n] === 0) { j += 2; continue; }
    e1 = ey[n] + es; ey[n] = e1; e0 = ex[n];
    if (ek[n]) { w = (ew[n] + 1) & 31; ew[n] = w; e0 += sn[w]; if (e0 < 0) e0 = 0; else if (e0 > 240) e0 = 240; ex[n] = e0; }
    if (e1 > 212) { ea[n] = 0; sprite.hide(j); sprite.hide(j + 1); j += 2; continue; }
    for (i = 0; i < 4; i++) {
      if (ba[i]) {
        w = by[i] - e1;
        if (w < 12 && w > -18) {
          w = bx[i] - e0;
          if (w > -5 && w < 14) {
            ba[i] = 0; sprite.hide(2 + i); ea[n] = 0; s += 10; kl++; beep(80); boom(e0 + 4, e1); hud(); break;
          }
        }
      }
    }
    if (ea[n] === 0) { sprite.hide(j); sprite.hide(j + 1); j += 2; continue; }
    if (ek[n]) { sprite.put(j, 5, e0, e1, 2); sprite.put(j + 1, 6, e0 + 8, e1, 2); }
    else { sprite.put(j, 3, e0, e1, 1); sprite.put(j + 1, 4, e0 + 8, e1, 1); }
    j += 2;
    if (k === n) { wx = e0 + 4; wy = e1 + 8; eshot(); }
    if (e1 > py - 8) { w = e0 - x; if (w < 12 && w > -12) damage(); }
  }
  // ボス (12 き たおすと くる。よこに いったり きたり して たまを うつ)
  if (kl >= 12 && bh === 0) { bh = 8 + lv * 3; qx = 220; qv = 5; f9 = 0; beep(318); hud(); }
  if (bh) {
    qx += qv; if (qx < 8 || qx > 440) { qv = -qv; qx += qv; }
    wx = qx >> 1;
    w = wx;
    for (i = 0; i < 4; i++) { sprite.put(20 + i, 10 + i, w, 24, 3); sprite.put(24 + i, 14 + i, w, 32, 3); w += 8; }
    f9++;
    if (f9 >= 9) { f9 = 0; wx = (qx >> 1) + 3 + rnd(19); wy = 42; eshot(); wx = qx >> 1; }
    for (i = 0; i < 4; i++) {
      if (ba[i] && by[i] < 40 && by[i] > -20) {
        w = bx[i] - wx;
        if (w > -4 && w < 29) {
          ba[i] = 0; sprite.hide(2 + i); bh--; beep(212);
          if (bh === 0) {
            for (j = 20; j < 28; j++) sprite.hide(j);
            s += 100; kl = 0; if (lv < 9) { lv++; es = 2 + lv / 3; } boom(wx + 12, 28); beep(636); hud(); break;
          }
        }
      }
    }
  }
  // てきの たま
  for (i = 0; i < 4; i++) {
    if (sa[i] === 0) continue;
    j = sy[i] + 6; sy[i] = j;
    if (j > 216) { sa[i] = 0; sprite.hide(6 + i); continue; }
    w = sx[i];
    sprite.put(6 + i, 8, w - 3, j, 0);
    if (j > py - 9 && j < py + 8) { w -= x; if (w > 0 && w < 15) { damage(); sa[i] = 0; sprite.hide(6 + i); } }
  }
  // ばくはつ
  if (xt > 0) { xt--; if (xt === 0) sprite.hide(28); else sprite.put(28, xt > 2 ? 19 : 20, xx, xy, 1); }
  if ((t & 7) === 0) print(1, 3, t); if (m <= 0) gameover();
  wait2();
}
