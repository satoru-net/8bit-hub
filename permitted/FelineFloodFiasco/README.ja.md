# Feline Flood Fiasco 日本語版 (非公式)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

水に しずんで いく たてものから ねこを たすけだす NES の パズル **Feline Flood Fiasco** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Feline Flood Fiasco** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 50、2022)
  - ソース: https://github.com/potatolain/feline-flood-fiasco
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/felineflood_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783](https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783) (日本語版などを 作る ときに 使った 版、2024-01-26)

下の 説明に 出て くる [`original/`](original/) は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ
    git clone https://github.com/potatolain/feline-flood-fiasco original
    git -C original checkout 0b5f73b3378e19c72c494710dbd46c040a14d783

元の ROM (md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/felineflood.nes` に 置きます。

## 中身

| 場所 | 何か |
|---|---|
| [`original/`](original/) (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `0b5f73b` を そのまま)。ライセンスは `original/LICENSE` |
| `original/felineflood.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの。md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) |
| `ja/felineflood_ja.nes` | 日本語版の ROM |
| [`ja/felineflood_ja.py`](ja/felineflood_ja.py) | 元の ROM から 日本語版を 作る スクリプト |
| [`ja/kana8.json`](ja/kana8.json) | 文字の 字形 (8×8)。かな・記号・漢字の「使」は 美咲ゴシック第2 (門真なむ氏) |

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
- 元の ゲームは 背景と スプライトが 同じ パターン表 0 を 使い、パターン表 1 は 空。そこに 表 0 を 写して 背景だけ 向け、
  主人公の 絵の 所 (背景では 使わない) に かなの 字形を 描く。スプライトの 絵は 元の まま
- 上の 「Level:」は、プログラムが 1 字ずつ 書く 所の 字を かえる

「Ludum Dare #50 (04/22)」「Copyright 2022」と、道具の 名前 「NES Puzzle Maker / https://puzzle.nes.science」は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Feline Flood Fiasco! | ネコホテル おおみず そうどう! |
| Created With | 使ったツール: |
| Level: | レベル: |
| How To Play | あそびかた |
| Save the cats! | ねこを たすけよう! |
| Delay flowing water | みずの ながれを おくらせよう |
| Get to the exit alive! | ぶじに でぐちへ いこう! |
| - Paused - | - ポーズ - |
| Continue | つづける |
| Retry level | やりなおす |
| Stuck? Press start (enter) to reset. | うごけない? スタートで さいしょから やりなおせる |
| Congratulations! | おめでとう! |
| You escaped! | だっしゅつ せいこう! |
| Thank you for playing! | あそんで くれて ありがとう! |
| Cats saved: | たすけた ねこ: |
| Your time: | かかった じかん: |
| - You Escaped! - | - だっしゅつ せいこう! - |
| You managed to safely escape the flooded building with all of the cats,with seconds to spare. | ねこを ぜんぶ つれて、 / みずびたしの ホテルから / ぶじに にげだしました。 / あと すこしで / まにあわない ところでした! |
| - Congratulations! - | - おめでとう! - |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームは **MIT ライセンス** です ([`LICENSE`](LICENSE)、作者が 決めた もの)。権利は すべて 元の 作者に あります。使う ときは、この ライセンスに したがって ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
