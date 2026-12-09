// おもちゃの こうしん (うた チップの サンプル): モーツァルトの「トルコ行進曲」(1783 年) の メロディに、この サイトで 書いた 歌詞を のせて つくよみちゃんが 歌う
// sing.load で よみこみ、sing.state() が 2 に なったら bgm と sing.go() を 同時に。歌は 8 分音符 中心の やさしい 線、ピアノの はやい 16 分音符は bgm の メロディが ひく
// 曲の ならび: A Z (1 ばん) B Z (2 ばん) C C (サビ) Z (おわり)。どの パートも 1 だん 16 はく (テンポ 120 で 480 コマ)
palette.bg([0x02, 0x17, 0x16, 0x30]);  // よるの へや: こい あお・き の ちゃいろ・あか・しろ
palette.sprite([0x02, 0x16, 0x30, 0x36, 0x02, 0x0F, 0x28, 0x36, 0x02, 0x30, 0x0F, 0x16, 0x02, 0x28, 0x16, 0x30]);  // ふく・ぼうし・しろい ズボン・たいこ
tile.set(1, ["11111111","02222220","00222200","00222200","00022000","00022000","00000000","00000000"]);  // あかい はた
tile.set(2, ["11111111","03333330","00333300","00333300","00033000","00033000","00000000","00000000"]);  // しろい はた
tile.set(3, ["11111101","11111101","11111101","00000000","11011111","11011111","11011111","00000000"]);  // ゆかの いた
tile.set(4, ["11111111","12222221","12233221","12322321","12333321","12322321","12222221","11111111"]);  // つみき (A)
tile.set(5, ["11111111","11333111","13111311","13111311","13111311","11333111","11111111","11111111"]);  // つみき (O)
tile.set(6, ["11111111","11111111","11111111","11111111","11111111","11111111","11111111","11111111"]);  // はこ
tile.set(7, ["11111111","11111111","22222222","22222222","11111111","11111111","11111111","11111111"]);  // はこの おび
tile.set(8, ["11000000","11100000","01110000","00111000","00011100","00001110","00000111","00000011"]);  // あいた ふた
sprite.set(1, ["00111100","00111100","00121100","00111100","01111110","03333330","03133130","00333300"]);  // ぼうしと かお
sprite.set(2, ["00111100","01211210","11122111","11122111","11211211","11111111","31111113","01111110"]);  // あかい うわぎ
sprite.set(3, ["01111110","01100110","01100110","01100110","01100110","01100110","02200220","22202220"]);  // あし (そろえる)
sprite.set(4, ["01111110","01100110","01100110","01100110","01102200","01102200","02200000","22200000"]);  // あし (あげる)
sprite.set(5, ["30000003","03000030","03333330","02222220","01211210","01121120","02222220","00000000"]);  // たいこ (ばち を あげる)
sprite.set(6, ["00000000","00300300","03333330","02222220","01211210","01121120","02222220","00000000"]);  // たいこ (たたく)
sprite.set(7, ["21111000","21122100","21111000","20000000","20000000","20000000","20000000","20000000"]);  // はた (ぼうの 上)
sprite.set(8, ["20000000","20000000","20000000","20000000","20000000","20000000","20000000","20000000"]);  // はたの ぼう
let i = 0, t = 0, line = -1, was = 0, now = 0, mode = 0, k = 0, h = 0, x = 90, q = 0, s = 0, leg = 3, hit = 5, fr = 0, flap = 0, jy = 0, jv = 0, tn = 0, tw = 0, bn = 0, bw = 0, pk = 0, dir = 1, px = 0;
for (i = 0; i < 32; i++) { tile.put(i, 5, 1 + i % 2); tile.put(i, 16, 3); tile.put(i, 17, 3); tile.put(i, 27, 3); tile.put(i, 28, 3); tile.put(i, 29, 3); }
for (i = 0; i < 4; i++) { tile.put(1 + i, 15, 4 + i % 2); }
for (i = 0; i < 3; i++) { tile.put(2 + i, 14, 5 - i % 2); }
tile.put(2, 13, 4); tile.put(3, 13, 5); tile.put(3, 12, 4);
for (i = 0; i < 6; i++) { tile.put(25 + i, 13, 7); tile.put(25 + i, 14, 6); tile.put(25 + i, 15, 6); }
tile.put(25, 12, 8); tile.put(24, 11, 8);
print(2, 2, "おもちゃの こうしん");
print(2, 3, "モーツァルト「トルコ こうしんきょく」");
function soldiers() {
  // 3 にんの へいたい。まん中の 人は はたを もつ。りょうはしの 人は たいこ
  for (i = 0; i < 3; i++) {
    s = i * 5; h = x + i * 22; px = pk > 0 ? dir * 6 : 0;   // B で もちものを まえに つきだす
    sprite.put(s, 1, h, 104 + jy, 1);
    sprite.put(s + 1, i === 1 ? 7 : hit, (i === 1 ? h + 7 : h) + px, (i === 1 ? 96 : 117) + jy, i === 1 ? 0 : 3);
    sprite.put(s + 2, 2, h, 112 + jy, 0);
    sprite.put(s + 3, leg, h, 120 + jy, 2);
    if (i === 1) sprite.put(s + 4, 8, h + 7 + px, 104 + jy, 0);
  }
}
function start() {
  fr = frame();
  print(2, 19, "                            ");
  print(2, 21, "                            ");
  print(2, 24, "                            ");
  print(2, 19, "うたの じゅんび ちゅう…");
  sing.load("T120L8O3BまAよO4C4な<Bか>CのE4へD#やEでBこAとG#りAと>C4お<Aと>Cが<BブAリGキAのBへAいGたAいBおAきGだF#しE4たO3BぴAかO4C4ぴ<Bか>CボE4タD#ンEのBあAかG#いAう>C4わ<AぎBで>Cた<BいAこG#をAかEかFえDなC4ら<B4んA4だ>EたFいGこGがAなFれD4ばEくFまGもGうAさFぎD4もCつDみEきEのDまCち<B4を>CみDんEなEでDあCる<B4くBほAら>C4い<Bち>CにE4いD#ちEにBあAしG#をAそ>C4ろ<AえBて>Cつ<BきAよG#のAみEちFをDすC4す<B4むA4よ>AトBン>C#4ト<AンBた>C#い<BこAをG#なF#らG#しAてBすG#すEめAラBラ>C#4ラ<AラBふ>C#え<BもAふG#いF#てBゆG#こEうA4よAあBさ>C#4が<AくBる>C#ま<BでAげG#んF#きG#にAあBるG#こEうAラBラ>C#4ぼ<AくBら>C#わ<BおAもG#ちゃF#のBパG#レEエA4ド<BあAさO4C4ひ<Bが>CさE4しD#たEらBはAこG#えAか>C4え<AろBう>Cあ<BしAたG#もAまEたFあDいC4ま<B4しょA4う");
  mode = 1; leg = 3; hit = 5;
}
start();
while (true) {
  // t は ほんとうの コマ数 (frame() の すすみ を たす)。しょりが 1 コマに おさまらなくても 歌と ずれない
  t += (frame() - fr + 256) % 256; fr = frame();
  now = strig(0) ? 1 : 0;
  tn = touch.down() ? 1 : 0;
  // A か タッチで へいたいが ジャンプ (歌って いる あいだ)
  if (mode !== 3 && jy === 0 && ((now === 1 && was === 0) || (tn === 1 && tw === 0))) { jv = -7; beep(60); }
  bn = pad() & 64 ? 1 : 0;
  if (mode !== 3 && bn === 1 && bw === 0 && pk === 0) { pk = 12; beep(120); }
  if (pk > 0) pk--;
  if (jv !== 0 || jy < 0) { jy += jv; jv += 1; if (jy >= 0) { jy = 0; jv = 0; } }
  if (mode === 1 && sing.state() === 2) {
    print(2, 19, "                            ");
    bgm("T120V5L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8>C8O5B8A8G8A8O5B8A8G8A8O5B8A8G8F+8O5E4L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8B8O6C8<B8A8G+8A8E8F8D8C4<B4A4L16O5E8F8G8G8AGFED4E8F8G8G8AGFED4C8D8E8E8FEDCO4B4>C8D8E8E8FEDCO4B4L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8B8O6C8<B8A8G+8A8E8F8D8C4<B4A4L8O5AB>C+4<AB>C+<BAG+F+G+ABG+EAB>C+4<AB>C+<BAG+F+BG+EA4L8O5AB>C+4<AB>C+<BAG+F+G+ABG+EAB>C+4<AB>C+<BAG+F+BG+EA4L16O4BAG+AO5C8R8DC<B>CO5E8R8FED+EO5BAG+ABAG+AO6C4<A8B8O6C8<B8A8G+8A8E8F8D8C4<B4A4L8O5A8R8A8R8", "T120R4O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3E8R8O3B8R8O3E8R8O3B8R8O2B8R8O3F+8R8O3E8R8R4O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3D8R8O3A8R8O3E8R8O3A8R8R4O3C8R8O3G8R8O3G8R8O3D8R8O3C8R8O3G8R8O3G8R8O3D8R8O3A8R8O3E8R8O3E8R8O3B8R8O3A8R8O3E8R8O3E8R8R4O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3D8R8O3A8R8O3E8R8O3A8R8R4O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3D8O3D8O3D8O3D8O3E8O3E8O3E8O3E8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O2B8O2B8O3E8O3E8O3A8O3A8R4O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3D8O3D8O3D8O3D8O3E8O3E8O3E8O3E8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O3A8O2B8O2B8O3E8O3E8O3A8O3A8R4O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3E8R8O3A8R8O3D8R8O3A8R8O3E8R8O3A8R8O2A8R8A8R8", "T120V3R4R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4G8O4G8O4G8R8O4G8O4G8O4G8R8O4D+8O4D+8O4D+8R8O4G8R4R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4F8O4F8R8O4C8O4G+8O4G+8R8O4C8R4R8O4E8O4E8O4E8R8O4B8O4B8O4B8R8O4E8O4E8O4E8R8O4B8O4B8O4B8R8O4C8O4C8O4C8R8O4G+8O4G+8O4G+8R8O4C8O4C8O4C8R8O4G+8R4R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4F8O4F8R8O4C8O4G+8O4G+8R8O4C8R4R8O5C+8R8O5C+8R8O5C+8R8O5C+8R8O4F+8R8O4F+8R8O4G+8R8O4G+8R8O5C+8R8O5C+8R8O5C+8R8O5C+8R8O5D8R8O4G+8R8O5C+8R4R8O5C+8R8O5C+8R8O5C+8R8O5C+8R8O4F+8R8O4F+8R8O4G+8R8O4G+8R8O5C+8R8O5C+8R8O5C+8R8O5C+8R8O5D8R8O4G+8R8O5C+8R4R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4C8O4C8R8O4C8O4F8O4F8R8O4C8O4G+8O4G+8R8O4C8O5C8R8C8R8");
    sing.go();
    mode = 2; t = 0; line = -1; flap = 0;
  }
  if (mode === 2) {
    k = t / 240;  // はんぶんの だん (8 はく) ごと
    if (k !== line && k < 14) {
      line = k;
      if (k % 2 === 0) { print(2, 19, "                            "); print(2, 21, "                            "); }
      if (k === 0) print(2, 19, "まよなかの へやで ことりと おとが");
      if (k === 1) print(2, 21, "ブリキの へいたい おきだした");
      if (k === 2) print(2, 19, "ぴかぴか ボタンの あかい うわぎで");
      if (k === 3) print(2, 21, "たいこを かかえ ならんだ");
      if (k === 4) print(2, 19, "たいこが なれば くまも うさぎも");
      if (k === 5) print(2, 21, "つみきの まちを みんなで あるく");
      if (k === 6) print(2, 19, "ほら いちに いちに あしを そろえて");
      if (k === 7) print(2, 21, "つきよの みちを すすむよ");
      if (k === 8) print(2, 19, "トン トン たいこを ならして すすめ");
      if (k === 9) print(2, 21, "ララ ララ ふえも ふいて ゆこうよ");
      if (k === 10) print(2, 19, "あさが くるまで げんきに あるこう");
      if (k === 11) print(2, 21, "ララ ぼくらは おもちゃの パレード");
      if (k === 12) print(2, 19, "あさひが さしたら はこへ かえろう");
      if (k === 13) print(2, 21, "あしたも また あいましょう");
    }
    // 1 はく (30 コマ) で 1 ぽ。ばちは はくの はじめに たたく。いったり きたり する
    leg = (t / 15) % 2 === 0 ? 3 : 4;
    hit = t % 30 < 8 ? 6 : 5;
    q = (t / 2 + 82) % 384;
    x = q < 192 ? 8 + q : 392 - q; dir = q < 192 ? 1 : -1;
    if (t / 60 !== flap) { flap = t / 60; for (i = 0; i < 32; i++) tile.put(i, 5, 1 + (i + flap) % 2); }
    if (t > 3450 || sing.state() === 4) { bgm.stop(); mode = 3; leg = 3; hit = 5; print(2, 24, "A か タッチで もう いちど"); }
    if (mode === 2 && t < 300) print(2, 24, "A: ジャンプ  B: つきだす");
    if (mode === 2 && t >= 300 && t < 306) print(2, 24, "                    ");
  }
  if (mode === 3 && ((now === 1 && was === 0) || touch.count() > 0)) start();
  was = now; tw = tn; bw = bn;
  soldiers();
  vsync();
}
