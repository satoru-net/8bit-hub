// RE-8 デモ: BASIC-HUB の トップの DEMO を 8 ビットの ゲーム機に 移植した もの。
// 5 つの 場面 (まわる はなと とぶ もじ・おおきな もじと ほし・ゲームの 見本・RE-8 の きのう・はなび) を くりかえす。
// 画面を タッチすると まるい わが ひろがる。おどる キャラクターは 本物の ずんだもん (zunda(2))。曲も DEMO と 同じ (カノン・天国と地獄・トルコ行進曲・歓喜の歌)
palette.bg([0x0F, 0x12, 0x27, 0x30, 0x0F, 0x12, 0x27, 0x30, 0x0F, 0x12, 0x27, 0x30, 0x0F, 0x12, 0x27, 0x30]);
palette.sprite([0x0F, 0x28, 0x16, 0x30, 0x0F, 0x2A, 0x1A, 0x30, 0x0F, 0x21, 0x12, 0x30, 0x0F, 0x24, 0x14, 0x30]);
sprite.set(1, ["00111100","01111110","11122111","11222211","11222211","11122111","01111110","00111100"]);  // はなびら
sprite.set(2, ["00000000","00011000","00122100","01233210","01233210","00122100","00011000","00000000"]);  // はなの まんなか
sprite.set(3, ["00000000","00000000","00000000","00033000","00033000","00000000","00000000","00000000"]);  // ほし (ちいさい)
sprite.set(4, ["00010000","00010000","00313000","11333110","00313000","00010000","00010000","00000000"]);  // ほし (おおきい)
sprite.set(5, ["00100100","00011000","00111100","01211210","11111111","10111101","10100101","00011000"]);  // うちゅうじん
sprite.set(6, ["00100100","10011001","10111101","11211211","11111111","00111100","00100100","01000010"]);  // うちゅうじん (うごき)
sprite.set(7, ["00011000","00011000","00111100","01133110","11111111","11111111","11011011","10000001"]);  // じぶんの き
sprite.set(8, ["00011000","00033000","00033000","00033000","00011000","00000000","00000000","00000000"]);  // たま
sprite.set(9, ["00000000","00111100","01133110","01131110","01111110","01111110","00111100","00000000"]);  // ボール
sprite.set(10, ["00000000","00000000","00000000","11111111","13333331","11111111","00000000","00000000"]);  // バー
sprite.set(11, ["00000000","00000000","00011000","00133100","00133100","00011000","00000000","00000000"]);  // ひばな
sprite.set(12, ["00011000","00133100","00133100","00011000","00011000","00022000","00020000","00000000"]);  // うちあげ
sprite.set(13, ["00000000","00011000","00122100","01200210","01200210","00122100","00011000","00000000"]);  // わ (タッチ)
sprite.set(20, ["11111000","11000110","11000110","11111000","11011000","11001100","11000110","00000000"]);  // R
sprite.set(21, ["11111110","11000000","11000000","11111100","11000000","11000000","11111110","00000000"]);  // E
sprite.set(22, ["00000000","00000000","00000000","01111110","01111110","00000000","00000000","00000000"]);  // -
sprite.set(23, ["01111100","11000110","11000110","01111100","11000110","11000110","01111100","00000000"]);  // 8
sprite.set(24, ["11111000","11001100","11000110","11000110","11000110","11001100","11111000","00000000"]);  // D
sprite.set(25, ["11000110","11101110","11111110","11010110","11000110","11000110","11000110","00000000"]);  // M
sprite.set(26, ["01111100","11000110","11000110","11000110","11000110","11000110","01111100","00000000"]);  // O
tile.set(1, ["22222220","22222221","22222221","22222221","22222221","22222221","22222221","01111111"]);  // おおきな もじの ブロック (オレンジ)
tile.set(2, ["11111110","11111112","11111112","11111112","11111112","11111112","11111112","02222222"]);  // ブロック (あお)
tile.set(3, ["33333330","33333331","33333331","33333331","33333331","33333331","33333331","01111111"]);  // ブロック (しろ: ひかる)
const FX = [40, 39, 37, 33, 28, 22, 15, 8, 0, -8, -15, -22, -28, -33, -37, -39, -40, -39, -37, -33, -28, -22, -15, -8, 0, 8, 15, 22, 28, 33, 37, 39];
const FY = [0, 5, 10, 16, 20, 23, 26, 28, 28, 28, 26, 23, 20, 16, 10, 5, 0, -5, -10, -16, -20, -23, -26, -28, -28, -28, -26, -23, -20, -16, -10, -5];
const LX = [104, 102, 96, 86, 73, 58, 39, 20, 0, -20, -39, -58, -73, -86, -96, -102, -104, -102, -96, -86, -73, -58, -39, -20, 0, 20, 39, 58, 73, 86, 96, 102];
const LY = [0, 14, 28, 43, 53, 63, 70, 75, 76, 75, 70, 63, 53, 43, 28, 14, 0, -14, -28, -43, -53, -63, -70, -75, -76, -75, -70, -63, -53, -43, -28, -14];
const CX = [64, 63, 59, 53, 45, 36, 24, 12, 0, -12, -24, -36, -45, -53, -59, -63, -64, -63, -59, -53, -45, -36, -24, -12, 0, 12, 24, 36, 45, 53, 59, 63];
const CY = [0, 12, 24, 36, 45, 53, 59, 63, 64, 63, 59, 53, 45, 36, 24, 12, 0, -12, -24, -36, -45, -53, -59, -63, -64, -63, -59, -53, -45, -36, -24, -12];
const LET = [20, 21, 22, 23, 24, 21, 25, 26];   // R E - 8 D E M O
const BIG = [30, 17, 17, 30, 20, 18, 17, 31, 16, 16, 30, 16, 16, 31, 0, 0, 0, 31, 0, 0, 0, 14, 17, 17, 14, 17, 17, 14];   // 5×7 の R E - 8
const NOTE = [214, 190, 170, 160];
const SX = new Array(12).fill(0);
const SY = new Array(12).fill(0);
const SP = new Array(12).fill(0);
const BL = new Array(42).fill(0);
const AL = new Array(10).fill(0);
let w = 0, a = 0, b = 0, k = 0, q = 0, i = 0, j = 0, m = 0, v = 0, g = 0, x = 0, y = 0, e = 0;
let tx = 0, ty = 0, rr = 0;
let hx = 0, hy = 0, bx = 0, by = 0, vx = 0, vy = 0, ix = 0, idir = 1, left = 0, px = 0;

zunda(2);

// 画面を タッチ した ところに わを ひろげる。どの 場面でも 1 コマに 1 かい よぶ
function tick() {
  if (touch.count() > 0) { tx = touch.x(); ty = touch.y(); rr = 1; beep(120 + tx / 2); }
  if (rr > 0) {
    for (k = 0; k < 8; k++) {
      x = tx - 4 + CX[k * 4] * rr / 32; y = ty - 4 + CY[k * 4] * rr / 32;
      if (x < 0 || x > 248 || y < 0 || y > 232) sprite.hide(48 + k); else sprite.put(48 + k, 13, x, y, (rr / 4) % 4);
    }
    rr++;
    if (rr > 28) { rr = 0; for (k = 0; k < 8; k++) sprite.hide(48 + k); }
  }
  vsync();
}
function waitf(n) { for (j = 0; j < n; j++) tick(); }
function cls() {
  for (k = 0; k < 48; k++) sprite.hide(k);
  for (k = 0; k < 30; k++) print(0, k, "                                ");
}

function turk() { bgm("T126V12[L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8>C8O5B8A8G8A8O5B8A8G8A8O5B8A8G8F+8O5E4L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8>C8O5B8A8G8A8O5B8A8G8A8O5B8A8G8F+8O5E4L16O5E8F8G8G8AGFED4E8F8G8G8AGFED4C8D8E8E8FEDCO4B4>C8D8E8E8FEDCO4B4L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8B8O6C8<B8A8G+8A8E8F8D8C4<B4A4L8O5AB>C+4<AB>C+<BAG+F+G+ABG+EAB>C+4<AB>C+<BAG+F+BG+EA4]0", "[L8R4O3ARERARERARERARERERBRERBRO2BRO3F+RERL8R4O3ARERARERARERARERERBRERBRO2BRO3F+RERL8R4O3CRGRGRDRCRGRGRDRARERERBRARERERL8R4O3ARERARERARERARERARERARDRARERARL8R4O3AAAAAAAADDDDEEEEAAAAAAAAO2BBO3EEAA]0", "V8[L8R4RO4CCCRCCCRCCCRCCCRGGGRGGGRD+D+D+RGL8R4RO4CCCRCCCRCCCRCCCRGGGRGGGRD+D+D+RGL8R4RO4EEERBBBREEERBBBRCCCRG+G+G+RCCCRG+L8R4RO4CCCRCCCRCCCRCCCRCCCRCFFRCG+G+RCL8R4RO5C+RC+RC+RC+RO4F+RF+RG+RG+RO5C+RC+RC+RC+RDRO4G+RO5C+]0"); }

// 1: まわる はなと とぶ もじ
function scene1() {
  cls();
  print(4, 26, "がめんを タッチするのだ!");
  talk("がめんを タッチするのだ!", 13);
  for (w = 0; w < 480; w++) {
    a = (w / 3) % 32;
    for (k = 0; k < 8; k++) { q = (a + k * 4) % 32; sprite.put(k, 1, 124 + FX[q], 92 + FY[q], k % 4); }
    sprite.put(8, 2, 124, 92, (w / 20) % 4);
    b = 31 - (w / 2) % 32;
    for (k = 0; k < 8; k++) { q = (b + k * 3) % 32; sprite.put(9 + k, LET[k], 124 + LX[q], 92 + LY[q], (k + w / 16) % 4); }
    tick();
  }
}

// 2: おおきな もじと ほし
function big(k, t) {
  for (j = 0; j < 7; j++) {
    m = 16;
    for (i = 0; i < 5; i++) { if (BIG[k * 7 + j] & m) tile.put(3 + k * 7 + i, 7 + j, t); m = m / 2; }
  }
}
function stars() {
  q = rnd(12); SP[q] = (SP[q] + 1) % 3;
  if (SP[q] === 0) sprite.hide(20 + q);
  if (SP[q] === 1) sprite.put(20 + q, 3, SX[q], SY[q], q % 4);
  if (SP[q] === 2) sprite.put(20 + q, 4, SX[q], SY[q], q % 4);
}
function wstars(n) { for (v = 0; v < n; v++) { stars(); tick(); } }
function scene2() {
  cls();
  for (k = 0; k < 12; k++) { SX[k] = 8 + rnd(236); SY[k] = 8 + rnd(36); if (k % 2) SY[k] = 160 + rnd(28); SP[k] = 0; }
  for (k = 0; k < 4; k++) { big(k, 1 + k % 2); beep(NOTE[k]); wstars(14); }
  print(8, 18, "ようこそ 8ビットの せかいへ");
  talk("ようこそ、8ビットの せかいへ", 13);
  wstars(60);
  print(6, 21, "プログラムで えも おとも つくれるのだ");
  talk("プログラムで、えも おとも つくれるのだ", 13);
  for (g = 0; g < 4; g++) for (k = 0; k < 4; k++) { big(k, 3); beep(NOTE[k] / 2); wstars(3); big(k, 1 + (k + g) % 2); wstars(3); }
  wstars(90);
}

// 3: あんな ゲームも こんな ゲームも
function blocks() {
  for (k = 0; k < 42; k++) { BL[k] = 1; tile.put(2 + (k % 14) * 2, 16 + k / 14, 1 + (k / 14) % 2); tile.put(3 + (k % 14) * 2, 16 + k / 14, 1 + (k / 14) % 2); }
  left = 42;
}
function scene3() {
  cls();
  print(2, 1, "あんな ゲームも");
  talk("あんな ゲームも", 13);
  for (k = 0; k < 10; k++) AL[k] = 1;
  ix = 40; idir = 1; hy = 0; bx = 120; by = 176; vx = 3; vy = -2;
  for (w = 0; w < 660; w++) {
    if (w === 150) { print(2, 13, "こんな ゲームも"); talk("こんな ゲームも", 13); blocks(); }
    if (w === 480) { print(0, 1, "                                "); print(1, 1, "ぜんぶ JavaScriptで うごくのだ!"); talk("ぜんぶ ジャバスクリプトで うごくのだ!", 13); }
    // うちゅうじん
    if (w % 4 === 0) { ix += idir * 2; if (ix > 100 || ix < 16) idir = -idir; }
    e = 0;
    for (k = 0; k < 10; k++) { if (AL[k]) { e++; sprite.put(k, 5 + (w / 16) % 2, ix + (k % 5) * 24, 28 + (k / 5) * 14, 1 + k / 5); } else sprite.hide(k); }
    if (e === 0) for (k = 0; k < 10; k++) AL[k] = 1;
    hx = 120 + FX[(w / 2) % 32] * 2;
    sprite.put(10, 7, hx, 84, 2);
    if (hy <= 0 && w % 24 === 0) { hy = 76; px = hx; beep(60); }
    if (hy > 0) {
      hy -= 4; sprite.put(11, 8, px, hy, 0);
      for (k = 0; k < 10; k++) if (AL[k] && Math.abs(px - (ix + (k % 5) * 24)) < 8 && Math.abs(hy - (28 + (k / 5) * 14)) < 8) { AL[k] = 0; hy = 0; beep(400); }
      if (hy < 20) hy = 0;
      if (hy <= 0) sprite.hide(11);
    }
    // ブロックくずし
    if (w >= 150) {
      bx += vx; by += vy;
      if (bx < 8 || bx > 240) { vx = -vx; bx += vx * 2; beep(250); }
      if (by < 112) { vy = -vy; by = 112; beep(250); }
      if (by > 196) { vy = -vy; by = 196; beep(320); }
      q = by + 4;
      if (q >= 128 && q < 152) { i = (bx + 4 - 16) / 16; j = (q - 128) / 8; if (i >= 0 && i < 14 && BL[j * 14 + i]) { BL[j * 14 + i] = 0; tile.put(2 + i * 2, 16 + j, 0); tile.put(3 + i * 2, 16 + j, 0); vy = -vy; beep(100 + j * 30); left--; if (left === 0) blocks(); } }
      sprite.put(12, 9, bx, by, 0);
      x = bx - 8; if (x < 8) x = 8; if (x > 224) x = 224;
      sprite.put(13, 10, x, 204, 2); sprite.put(14, 10, x + 8, 204, 2); sprite.put(15, 10, x + 16, 204, 2);
    }
    tick();
  }
}

// 4: RE-8 の どくじ きのう (ほんものの めいれいも ならべて みせる)
function scene4() {
  cls();
  print(5, 1, "RE-8 の どくじ きのう");
  print(4, 4, "うたも うたえる");
  print(6, 6, "sing.load(...)");
  talk("うたも うたえるのだ", 13); talk.wait();
  bgm.stop();
  sing.load("T110O4L8Cら Dら Eら Fら G4う G4た A8の G8し F4い E4な D2の C2だ");
  while (sing.state() !== 2) tick();
  sing.go();
  while (sing.state() !== 4) tick();
  turk();
  print(4, 9, "おしゃべりも できる");
  print(6, 11, "talk(\"こんにちは\")");
  talk("こんにちは なのだ!", 13); talk.wait(); waitf(30);
  print(4, 14, "JavaScriptで かける");
  print(6, 16, "for (i = 0; i < 3; i++)");
  talk("ジャバスクリプトで かけるのだ", 13); talk.wait(); waitf(120);
}

// 5: はなび
function scene5() {
  cls();
  print(3, 12, "RE-8で ゲームを つくるのだ!");
  talk("アールイーエイトで、ゲームを つくるのだ!", 13);
  print(7, 26, "はなび たーまやー!");
  talk("はなび、たーまやー!", 13);
  for (g = 0; g < 9; g++) {
    x = 40 + rnd(176); y = 24 + rnd(56); e = g % 4;
    for (w = 0; w < 24; w++) { sprite.put(16, 12, x, 200 - (200 - y) * w / 24, 0); beep(40 + w * 4); tick(); }
    sprite.hide(16); beep(900);
    for (v = 1; v < 12; v++) {
      for (k = 0; k < 16; k++) {
        a = x + CX[k * 2] * v / 5; b = y + CY[k * 2] * v / 8;
        if (a < 0 || a > 248 || b < 0 || b > 232) sprite.hide(k); else sprite.put(k, 11, a, b, (e + v / 4) % 4);
      }
      tick(); tick();
    }
    for (k = 0; k < 16; k++) sprite.hide(k);
  }
  waitf(90);
}

while (true) {
  bgm("T132V12[L8O5EGO6CO5GEGO6C4O5FAO6CO5AFAO6C4O5DGBGDGB4O6C4O5G4E4C4]0", "[L4O4CCGGFFAAGGBBO4CGC2]0", "V9[L1O4EFDE]0");
  scene1();
  scene2();
  bgm("T150V12L8O5[C2DFEDG4G4GAEFD4D4DFEDC>C<BAGFED]0", "L8O3[CRGRGR>DR<CRGRCRGRGR>DR<GR>DR<FR>CR<GR>DR<]0", "V9L8O4[RERERBRBRERERERERBRBRBRBRARARBRB]0");
  scene3();
  turk();
  scene4();
  bgm("T144V13[L4O4F#F#GAAGF#EDDEF#F#4.E8E2L4O4F#F#GAAGF#EDDEF#E4.D8D2L4O4EEF#DEF#8G8F#DEF#8G8F#EDE<A2L4O4F#F#GAAGF#EDDEF#E4.D8D2]0", "V10[L4O4DDEF#F#EDC#<AA>C#DD4.C#8C#2L4O4DDEF#F#EDC#<AA>C#DC#4.<A8A2L4O4C#C#D<A>C#D8E8D<A>C#D8E8D#<BBB>C#2L4O4DDEF#F#EDC#<AA>C#DC#4.<A8A2]0", "[L2O3DD<A>C#DD<AAL2O3DD<A>C#DD<A>DL2O2A>D<A>D<AB4>E4<E4E4AL2O3DD<A>C#DD<A>D]0");
  scene5();
}
