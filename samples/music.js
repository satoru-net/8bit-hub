// おんがく ボックス (音楽だけ): ←→ で 曲を えらび、A で ならす・とめる。
// 曲は クラシック 4 曲 (著作権の 切れた 曲。メロディは 作曲者の もの、3 パートの 編曲は この サイト):
// ベートーヴェン「交響曲 第9番」の よろこびの うた / ドヴォルザーク「交響曲 第9番 新世界より」第2楽章 (家路) / モーツァルト「きらきら星変奏曲」の 主題 / パッヘルベル「カノン」
// カノンは 6 パート: ファミコンの 3 音に、カセットの 音の 部品 N163 (ナムコの 部品の まね) で 3 音 足した もの (bgm の 4 つめから 先)
sprite.set(1, ["00033000","00033300","00033030","00033000","00033000","03333000","33333000","03330000"]);  // おんぷ
tile.set(1, ["11111111","11111111","00000000","00000000","00000000","00000000","00000000","00000000"]);
let n = 0, on = 1, p = 0, last = 0, t = 0, i = 0, sp = 8;
function play() {
  if (n === 0) { sp = 10; bgm("T112L4V10O5[E E F G G F E D C C D E E. D8 D2 E E F G G F E D C C D E D. C8 C2 D D E C D E8F8 E C D E8F8 E D C D <G2> E E F G G F E D C C D E D. C8 C2]0", "T112L2O3[C C G G C C G G C C G G C C G C G C G C G G C G C C G G C C G C]0", "T112L8V4O4[CEGECEGE<B>DGD<B>DGDCEGECEGE<B>DGD<B>DGDCEGECEGE<B>DGD<B>DGDCEGECEGE<B>DGDCEGE<B>DGDCEGE<B>DGDCEGE<B>DGD<B>DGDCEGE<B>DGDCEGECEGE<B>DGD<B>DGDCEGECEGE<B>DGDCEGE]0"); }
  if (n === 1) { sp = 16; bgm("T66L4V9O5[E. G8 G2 E. D8 C2 D E G E D1 E. G8 G2 E. D8 C2 D E D C C1]0", "T66L1O3[C C G G C C G C]0", "T66L1V3O4[G G B B G G B G]0"); }
  if (n === 2) { sp = 8; bgm("T120L4V10O5[C C G G A A G2 F F E E D D C2 G G F F E E D2 G G F F E E D2 C C G G A A G2 F F E E D D C2]0", "T120L2O3[C C F C F C G C C F C G C F C G C C F C F C G C]0", "T120L8V4O4[CEGECEGECFAFCEGECFAFCEGE<B>DGDCEGECEGECFAFCEGE<B>DGDCEGECFAFCEGE<B>DGDCEGECEGECFAFCEGECFAFCEGE<B>DGDCEGE]0"); }
  if (n === 3) { sp = 12; bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V9@1[R1]12[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V7@3L2O4[GDEB>C<G>C<D]0", "T120V5@2O6L8[R1R1R1R1R1R1R1R1 L8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0"); }
}
function title() {
  print(4, 8, "                        ");
  print(4, 10, "                        ");
  if (n === 0) { print(6, 8, "1. よろこびの うた"); print(9, 10, "ベートーヴェン"); }
  if (n === 1) { print(6, 8, "2. いえじ"); print(9, 10, "ドヴォルザーク"); }
  if (n === 2) { print(6, 8, "3. きらきらぼし へんそうきょく"); print(9, 10, "モーツァルト"); }
  if (n === 3) { print(6, 8, "4. カノン (6 おん)"); print(9, 10, "パッヘルベル"); }
  print(6, 12, "                    ");
  if (on) print(12, 12, "♪ ならす"); else print(12, 12, "■ とめた");
}
for (i = 0; i < 32; i++) { tile.put(i, 3, 1); tile.put(i, 26, 1); }
print(8, 5, "おんがく ボックス");
print(3, 23, "←→ で えらぶ  A で ならす・とめる");
title();
play();
while (true) {
  p = pad();
  if (p !== last) {
    if ((p & 1) || (p & 2)) {
      if (p & 1) n++; else n--;
      if (n > 3) n = 0;
      if (n < 0) n = 3;
      on = 1; play(); title();
    }
    if (p & 128) { if (on) { bgm.stop(); on = 0; } else { play(); on = 1; } title(); }
  }
  last = p;
  if (on) t++;
  for (i = 0; i < 6; i++) sprite.put(i, 1, 48 + i * 30, 140 + ((t / sp + i) % 4) * 6, i % 4);
  vsync();
}
