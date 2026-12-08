// おとくらべ: 同じ 曲 (パッヘルベルの カノン) を、カセットの 中の 音の 部品 (拡張音源) を かえて 鳴らす。
// ←→ で 部品を えらぶ。sound.chip("n163") の ように 書くと、bgm の 4 つめ から 先の パートが その 部品で 鳴る。
//   なし  … ファミコン 本体の 3 音だけ
//   N163 … ナムコ。小さな メモリに 波の 形を 置いて 鳴らす (ここでは 3 音 足す)
//   VRC6 … コナミ。矩形波 2 つと のこぎり波 1 つ
//   VRC7 … コナミ。ヤマハの FM 音源 (OPLL) を 小さく した もの。@ は 部品に 入って いる 音色の 番号
//   ディスク … ディスクシステム。64 こ の 波の 形で 1 音 足す
// 曲は 著作権の 切れた クラシック。編曲は この サイト
sprite.set(1, ["00033000","00033300","00033030","00033000","00033000","03333000","33333000","03330000"]);
tile.set(1, ["11111111","11111111","00000000","00000000","00000000","00000000","00000000","00000000"]);
let n = 1, p = 0, last = 0, t = 0, i = 0;
function play() {
  if (n === 0) { sound.chip("none"); bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0"); }
  if (n === 1) { sound.chip("n163"); bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V9@1[R1]12[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V7@3L2O4[GDEB>C<G>C<D]0", "T120V5@2O6L8[R1R1R1R1R1R1R1R1 L8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0"); }
  if (n === 2) { sound.chip("vrc6"); bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V9@1[R1]12[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V5@2O6L8[R1R1R1R1R1R1R1R1 L8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V8L2O4[GDEB>C<G>C<D]0"); }
  if (n === 3) { sound.chip("vrc7"); bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V13@4[R1]12[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V11@8L2O4[GDEB>C<G>C<D]0", "T120V11@11O6L8[R1R1R1R1R1R1R1R1 L8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0"); }
  if (n === 4) { sound.chip("fds"); bgm("T120V9[R1]4[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120L2O3[CGAEFCFG]0", "T120V6[R1]8[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0", "T120V14@0[R1]12[L2O5EDC<BAGAB>L4CEGFECEDC<A>C<G>FAGFL8CEGE<B>DGD CEAE<B>EGE <A>CFC<G>CEC <A>CFC<B>DGD]0"); }
}
function title() {
  print(4, 10, "                        ");
  print(4, 12, "                        ");
  if (n === 0) { print(10, 10, "なし (3 おん)"); print(6, 12, "ファミコン ほんたい だけ"); }
  if (n === 1) { print(10, 10, "N163 (6 おん)"); print(6, 12, "ナムコ  なみの かたち"); }
  if (n === 2) { print(10, 10, "VRC6 (6 おん)"); print(6, 12, "コナミ  のこぎりなみ"); }
  if (n === 3) { print(10, 10, "VRC7 (6 おん)"); print(6, 12, "コナミ  FM おんげん"); }
  if (n === 4) { print(10, 10, "ディスク (4 おん)"); print(6, 12, "ディスクシステム"); }
}
for (i = 0; i < 32; i++) { tile.put(i, 3, 1); tile.put(i, 26, 1); }
print(10, 5, "おとくらべ");
print(7, 7, "カノン  パッヘルベル");
print(4, 23, "←→ で カセットの ぶひんを かえる");
title();
play();
while (true) {
  p = pad();
  if (p !== last && ((p & 1) || (p & 2))) {
    if (p & 1) n++; else n--;
    if (n > 4) n = 0;
    if (n < 0) n = 4;
    play(); title();
  }
  last = p;
  t++;
  for (i = 0; i < 6; i++) { if ((n === 0 && i > 2) || (n === 4 && i > 3)) sprite.hide(i); else sprite.put(i, 1, 48 + i * 30, 150 + ((t / 8 + i) % 4) * 6, i % 4); }
  vsync();
}
