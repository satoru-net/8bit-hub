// しゃべる クイズ: 読み上げ (talk)・メニュー (menu)・タッチ・保存 (keep)・ふるえる (rumble)・音声入力 (listen) を まとめて 使う サンプル
// せいかいは talk("[いいね]…") で ずんだもんが 両手を あげて よろこび、ざんねんは talk("[ざんねん]…") で うでを 組んで なみだ顔
// しゃべって いる とちゅうでも こたえられる (読むのを やめて すすむ)。A・B・画面で 話を とばせる
// もんだいも この サイトで 作った もの。いちばん いい 点は この 端末の 中に 保存する
sprite.set(1, ["00333300","03000030","00000030","00000300","00003000","00003000","00000000","00003000"]);  // ？
zunda(2);  // ずんだもんを いつも 出す (0 出さない・1 声の ときだけ)
let tries = 0, mode = 0, q = 0, a = 0, ans = 0, score = 0, best = 0, i = 0, again = 0;
function cls() { for (i = 4; i < 28; i++) print(1, i, "                              "); }
// A か 画面を おしてから 聞く (おしてから しゃべる)。聞いて いる あいだは 音が 止まる
function push() {
  print(2, 20, "A か がめんを おしてね  ");
  while (pad() !== 0) vsync();
  i = touch.count();
  while (true) { if (pad() & 128) break; if (touch.count() > 0) break; vsync(); }
  print(2, 20, "きいてるよ… こたえてね");
}
// しゃべり おわるのを まつ。とちゅうで A・B か 画面を おすと、しゃべるのを やめて すすむ
function hear() {
  while (pad() !== 0) vsync();
  i = touch.count();
  while (talk.state() === 1) { if ((pad() & 192) || touch.count() > 0) { talk.stop(); break; } vsync(); }
  while (pad() !== 0) vsync();
}
// まちがえた ときの 4 パターン (つづけて 同じに ならない): うで組み なみだ顔・なき声・へろへろ・おしい
let ow = 0;
function oops() {
  ow = (ow + 1 + rnd(3)) % 4;
  if (ow === 0) talk("[ざんねん]ざんねんなのだ。");
  if (ow === 1) talk("[なみだめ]うう、ちがったのだ…");
  if (ow === 2) talk("[ヘロヘロ]まちがえちゃったのだ…");
  if (ow === 3) talk("[ざんねん]おしいのだ！ つぎは がんばるのだ。");
}
function miss() { tries++; print(2, 20, "きこえなかった…      "); if (tries < 2) talk("もう いちど いってほしいのだ。"); else talk("ボタンで えらんでほしいのだ。"); hear(); }
function ask(q) {
  a = 0; tries = 0;
  if (q === 0) {
    print(2, 10, "いちねんは なんにち？");
    talk("いちねんは なんにちなのだ？");
    if (mode === 1) {
      print(6, 14, "365にち");
      print(6, 16, "300にち");
      print(6, 18, "400にち");
      hear();
      while (a === 0 && tries < 2) { push(); a = listen("365にち,300にち,400にち"); if (a === 0) miss(); }
      print(2, 20, "                      ");
    }
    if (a === 0) a = menu(4, 14, "365にち,300にち,400にち"); else a = a - 1;
    ans = 0;
  }
  if (q === 1) {
    print(2, 10, "にじの いろは いくつ？");
    talk("にじの いろは いくつなのだ？");
    if (mode === 1) {
      print(6, 14, "5つ");
      print(6, 16, "7つ");
      print(6, 18, "9つ");
      hear();
      while (a === 0 && tries < 2) { push(); a = listen("5つ,7つ,9つ"); if (a === 0) miss(); }
      print(2, 20, "                      ");
    }
    if (a === 0) a = menu(4, 14, "5つ,7つ,9つ"); else a = a - 1;
    ans = 1;
  }
  if (q === 2) {
    print(2, 10, "いちばん おおきい わくせいは？");
    talk("いちばん おおきい わくせいは どれなのだ？");
    if (mode === 1) {
      print(6, 14, "ちきゅう");
      print(6, 16, "もくせい");
      print(6, 18, "かせい");
      hear();
      while (a === 0 && tries < 2) { push(); a = listen("ちきゅう,もくせい,かせい"); if (a === 0) miss(); }
      print(2, 20, "                      ");
    }
    if (a === 0) a = menu(4, 14, "ちきゅう,もくせい,かせい"); else a = a - 1;
    ans = 1;
  }
  if (q === 3) {
    print(2, 10, "みずが こおるのは なんど？");
    talk("みずが こおるのは なんどなのだ？");
    if (mode === 1) {
      print(6, 14, "0ど");
      print(6, 16, "10ど");
      print(6, 18, "100ど");
      hear();
      while (a === 0 && tries < 2) { push(); a = listen("0ど,10ど,100ど"); if (a === 0) miss(); }
      print(2, 20, "                      ");
    }
    if (a === 0) a = menu(4, 14, "0ど,10ど,100ど"); else a = a - 1;
    ans = 0;
  }
  if (q === 4) {
    print(2, 10, "1 たす 2 かける 3 は？");
    talk("いち たす に かける さんは いくつなのだ？");
    if (mode === 1) {
      print(6, 14, "9");
      print(6, 16, "7");
      print(6, 18, "6");
      hear();
      while (a === 0 && tries < 2) { push(); a = listen("9,7,6"); if (a === 0) miss(); }
      print(2, 20, "                      ");
    }
    if (a === 0) a = menu(4, 14, "9,7,6"); else a = a - 1;
    ans = 1;
  }
  return a === ans;
}
while (true) {
  cls();
  print(2, 2, "しゃべる クイズ");
  sprite.put(0, 1, 200, 14, 1);
  best = keep.load(0);
  print(2, 5, "いちばん いい てん:"); print(13, 5, best);
  talk("しゃべる クイズを はじめるのだ。こたえかたを えらぶのだ。");
  print(2, 8, "こたえかたを えらんでね");
  mode = menu(4, 10, "ボタンや タッチで こたえる,こえで こたえる");
  score = 0;
  for (q = 0; q < 5; q++) {
    cls();
    print(2, 6, "だい"); print(5, 6, q + 1); print(7, 6, "もん");
    hear();
    a = ask(q) ? 1 : 0;
    talk.stop();  // しゃべって いる とちゅうで こたえたら、もんだいを 読むのを やめる
    if (a === 1) { score++; beep(150); print(2, 24, "せいかい！"); talk("[いいね]せいかいなのだ！"); }
    else { beep(600); rumble(20); print(2, 24, "ざんねん…"); oops(); }
    hear();
  }
  cls();
  print(2, 8, "てんすう"); print(11, 8, score); print(13, 8, "/ 5");
  if (score === 5) talk("[いいね]ぜんもん せいかい！ すごいのだ！");
  else talk("おつかれさまなのだ。");
  if (score > best) { keep.save(0, score); print(2, 10, "いちばん いい てんを こうしん！"); }
  hear();
  again = menu(4, 14, "もう いちど,おしまい");
  if (again === 1) { cls(); print(2, 8, "あそんで くれて ありがとう"); talk("また あそぶのだ。"); hear(); while (true) vsync(); }
}
