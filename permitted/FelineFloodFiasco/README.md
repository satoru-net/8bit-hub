# Feline Flood Fiasco 日本語版 (非公式)

水に しずんで いく たてものから ねこを たすけだす NES の パズル **Feline Flood Fiasco** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Feline Flood Fiasco** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 50、2022)
  - ソース: https://github.com/potatolain/feline-flood-fiasco
  - ライセンス: MIT ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/felineflood_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `0b5f73b` を そのまま)。ライセンスは `original/LICENSE` |
| `original/felineflood.nes` | 元の ROM (8BIT-HUB で 使って いる もの。md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) |
| `ja/felineflood_ja.nes` | 日本語版の ROM |
| `ja/felineflood_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

元の ROM は Retro Puzzle Maker の データを あてた もので、ソースの 文 (たとえば 「You have won!」) と 少し ちがいます。
スクリプトは ソースでは なく 元の ROM を 読みます。

## 作り方

```
python3 ja/felineflood_ja.py ja/felineflood_ja.nes
```

元の ROM の md5 を 確かめてから、文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。何回 作っても 同じ バイトに なります。

- 題・あそびかた・おわりの 画面は、PRG に そのまま 入って いる 名前表の 字を 書きかえる
- かちの 画面・ポーズ・「うごけない?」の 文は、PRG の 文字列を 同じ 長さの 中で 書きかえる
  (「Your time:」の うしろに 時間が 出るので 長さを 変えない。「Stuck? ...」は 38 字 ぜんぶ 書かれるので 空白で うめる)
- かなの 字形は、日本語に した あと 使わなく なった ASCII の タイル (大文字・記号) と、CHR で 空の タイル ($EB〜$EF) に 描く。
  元の ROM で 20 面 ぜんぶと メニューを 動かして、その タイルが ほかで 使われない ことを 確かめた

題の 「Feline Flood Fiasco!」、「Ludum Dare #50 (04/22)」「Copyright 2022」、はじめの 「Created With NES Puzzle Maker / https://puzzle.nes.science」(作った 道具の 名前)、
上の 「Level:」は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| How To Play | あそびかた |
| Save the cats! | ねこを たすけよう! |
| Delay flowing water | みずの ながれを おくらせよう |
| Get to the exit alive! | ぶじに そとに でよう! |
| - Paused - | - ポーズ - |
| Continue | つづける |
| Retry level | やりなおす |
| Stuck? Press start (enter) to reset. | うごけない? ポーズで やりなおし |
| Congratulations! | おめでとう! |
| You escaped! | だっしゅつ せいこう! |
| Thank you for playing! | あそんで くれて ありがとう! |
| Cats saved: | たすけた ねこ: |
| Your time: | かかった じかん: |
| - You Escaped! - | - だっしゅつ せいこう! - |
| You managed to safely escape the flooded building with all of the cats,with seconds to spare. | ねこを みんな つれて / みずびたしの たてものから / ぶじに でられたよ! / ほんとうに ぎりぎり / だったね! |
| - Congratulations! - | - おめでとう! - |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **MIT ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ MIT ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Feline Flood Fiasco — Japanese version (unofficial)

A Japanese (kana) version of the NES puzzle game **Feline Flood Fiasco** (Ludum Dare 50) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/feline-flood-fiasco, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` holds the author's source at the latest commit (`0b5f73b`) and the original ROM `felineflood.nes`
  (md5 `88855f15d87d8a48e8f11fa81f1fa7bd`; it is the Retro Puzzle Maker build, so some strings differ from the source).
- `ja/felineflood_ja.py` patches the original ROM into the Japanese one: `python3 ja/felineflood_ja.py ja/felineflood_ja.nes`.
  It checks the input md5 and is reproducible. It rewrites the raw nametables (title, how-to-play, ending) and the
  put_str strings (win screen, pause, the "Stuck?" hint) in place, keeping lengths where the code relies on them.
  Kana glyphs (Misaki font, `ja/kana8.json`) are drawn over ASCII tiles that no remaining text uses and over empty CHR tiles
  $EB–$EF (checked by running all 20 levels and the menus of the original ROM). Gameplay is unchanged.
- The title "Feline Flood Fiasco!", "Ludum Dare #50 (04/22)", "Copyright 2022", the "Created With NES Puzzle Maker" splash and
  the HUD "Level:" stay in English.
- Play it at https://8bit-hub.satoru.net/run/felineflood_ja .
