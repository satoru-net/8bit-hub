# 訳の きまり (Annalog 日本語版)
- ひらがなと カタカナだけ。漢字は 使えない。文節の あいだに 半角の 空白を 入れる (分かち書き)。
- 使える 記号: 半角の . , ! ? ' - : と 数字、英大文字、それと「。」「、」(窓の 中だけの 字)。文の 終わりは「。」、区切りは「、」。P.1・No. の 点は . の まま。長音「ー」は 書いて よい。
- 「...」は まん中の 点「・・・」で 書く (窓の 中だけの 字 $1a)。
- だく点・半だく点は 1 文字ぶんの 幅を 使う (「が」は 2 マス)。
- 1 行の 幅と 行数は 元の 文と 同じ 上限 (検査で 分かる)。元より 行を へらすのは よい。
- 行末の # % と、{...} [....] の 形、行頭の 空白や 空行 (かんばん) は 元の まま 残す。
- 元の 英文より 長く しない (文字数)。短く 自然な 話し言葉で。子どもも 読む。
- 名前: Anna アンナ / Alex アレックス / Nora ノラ / Nina ニナ / Stela ステラ / Laura ローラ / Martin マーチン /
  Roman ローマン / Elder ちょうろう / Smith Dominic かじやの ドミニク / Bruno ブルーノ / Marie マリー /
  Ivan イワン / Sandra サンドラ / Gronta グロンタ / Thurg サーグ / Gurg ガーグ / Hobok ホボク /
  orc オーク / grunt したっぱ / Chief おさ / Lieutenant ふくかん / human にんげん / mermaid にんぎょ /
  machine きかい / B-Remote ビーリモート / Bartik バルチク / console そうさばん / program プログラム /
  upgrade アップグレード / Queen じょおう / breaker ブレーカー / core コア / temple しんでん / city まち(とし)
- 命令や レジスタの 名前 (MOVE, SYNC, END, A, B, X, Y など) は 英大文字の まま。

## text0 で 足した ことば
- Corra コーラ (にんぎょ) / Queen Eirene エイレネ じょおう / Dr. Zoe Alda ゾーイ アルダ はかせ / Oktok オクトク
- ancient humans むかしの にんげん / peoples しゅぞく / vale たに / hut こや / ruins いせき / scouts ていさつ / farmers のうふ
- gene mutation いでんし かいぞう / Human Mutation Tank にんげん かいぞう タンク / technology ぎじゅつ / civilization ぶんめい
- Hanging Gardens くうちゅう ていえん (gardens ていえん) / Mermaid Village にんぎょの むら / Hot Spring おんせん
- Salt Mines しおの こうざん / Geothermal Station ちねつ はつでんしょ / sewers げすいどう / factory こうじょう
- Surface Access ちじょう でぐち / Holding Cells・cell ろうや / Temple of Peace へいわの しんでん
- key generator かぎ せいせいき / semaphore しんごうき / Monkey's Paw サルの て / mark on map ちずに しるしを つける

## text1 で 足した ことば
- the remote リモート / circuit かいろ / complex しせつ / ruins いせき / technology ぎじゅつ / civilization ぶんめい
- lava pits ようがんの あな / gateway ゲート / vale たに / gardens にわ / tower とう / hot spring おんせん
- war rhino いくさサイ / monster かいぶつ / crypt ちかの はか (tomb おはか) / Shadow Labs かげの けんきゅうじょ
- Corra コーラ / Zoe Alda ゾーイ アルダ / Pearl Of The World せかいの しんじゅ / potty おまる / cellar ちかしつ
- seaweed かいそう / waterway すいろ / caves どうくつ / reactivate さいきどう / self-destruct じばく

## text2 で 足した ことば
- Jerome ジェローム / Day N Nにちめ / CPU FIELD MANUAL p.N CPU マニュアル P.N / register レジスタ / value あたい
- instruction・opcode めいれい / condition じょうけん / debugger デバッガ / error エラー / loop ループ / Dad とうさん
- society しゃかい / culture ぶんか / wisdom ちえ / knowledge ちしき / desires よく / tools どうぐ / expedition たび / relic いぶつ

## 機械の 図の 名前 (src/tiles/diagram_*.ahi)

- 図の 上の 小さい 名前は カタカナに 描きかえた (build/ja_diagrams.py)。
- フォント: 「5x5 ノスタルジア 点中」 Rwi さん (https://booth.pm/ja/items/4442315)。M+ FONT LICENSE と 同じ 自由な ライセンス。
- 例: CARRIAGE ダイシャ / LIFT リフト / CRANE クレーン / CANNON タイホウ / SEMAPHORE シンゴウキ / LAUNCHER ランチャー / TROMBONE ラッパ

## エンディングと スタッフの 画面 (build/ja_epilogue.py、2026-12-12)
- 訳は build/ja_epilogue.py の 中の 表。直したら `python3 build/ja_epilogue.py` を 走らせて から make。
- ボスの 名前は カタカナ (POLYCLOPS ポリクロプス など)、CHIEF GRONTA は おさ グロンタ。人の 名前・会社・サイトの 名前は 元の まま。
- FOR GREAT JUSTIN は 人の 名前の しゃれ なので 元の まま。
- PUBLISHED BY と CREATIVE COMMONS ASSETS と、スタッフの 画面の MUSIC: も わざと 英語の まま (エンディングは おんがく。はつばい・はっこうもと は ニュアンスが ちがう、2026-12-13)。
- 電源の ない 機械の 文 (ERROR: NO POWER / ON CIRCUIT N) は src/diagram.asm の 中。
