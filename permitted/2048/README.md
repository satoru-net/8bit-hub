# 2048 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の ゲーム **2048** に、かなの 日本語と、タイルが すべる 途中の 動きを 足した 版です。

- 元の ゲーム: **2048** — 作者 **mmuszkow** (Maciek) さん
  - ソース: https://github.com/mmuszkow/2048-nes (コミット `d0b2841`、2019-02-21)
  - 作者が 元の ゲームに つけた ライセンス: Unlicense (パブリックドメイン、`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 版です。
- この 版も Unlicense (パブリックドメイン) と して 置きます。かなの 字形は 美咲フォント (門真なむ氏) です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd](https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd) (日本語版などを 作る ときに 使った 版、2019-02-21)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/mmuszkow/2048-nes original
    git -C original checkout d0b2841384b7881619e53863d5bb7a27263ccccd

元の ROM は この 中の `2048.nes` です (md5 `641551f079494b522c1310d7947133d9`)。

The author's original source is **not included here**. See the author's GitHub (link above, commit `d0b2841`). Where this README says `original/`, it means a local copy made with the commands above; the original ROM is `2048.nes` in it.

## 元と ちがう ところ

- はじめの 画面と、おわりの 文 (右の はしに たてに 出る) を かなに しました。
- 方向キーを 押すと、タイルが 1 マスずつ すべります (元は 一度に 書きかわる)。動いて いる タイルの 前には、進む 向きの 白い 矢印 (スプライト) が 出ます。
- 同じ 数字の タイルは、2 枚 半分 重なって 白く 光り、光った まま 数字が ふえます。
- 新しい タイル (NEW) は、タイルが 動いて 空いた がわの 盤の 外から すべって 入って きます。前の 回の NEW の しるしは、次に 動かし はじめた ときに 消えます。
- 1 列 (よこは 左から、たては 上から) に「2・空き・4・8」と 並ぶと 2048 と 読めます。2・4・8 の 3 枚が その 場所に そろうと (2 つめは まだ ふさがって いる) リーチで、その 3 枚の まわりの 枠が 黄・白に 点めつして (2 つめの カードの 上下の 枠は 光らない) 盤の 外に「リーチ」。2 つめが 空くと 完成で、その 列が 光って 短い 曲が 鳴ります (音楽を 少し 止めて 鳴らす)。EASY だけ (クリア)。クリアした ところ (2048 の タイル、EASY では その 列も) は、スタートを 押すまで 白く 点めつし、まわりの 枠も 黄・白に 点めつします。
  どこに 動くか・何が 合わさるかは 元の `move()` の まま です (ルールは 同じ)。
- モード: はじめの 画面で 十字キーで えらぶ (スプライト、はじめは HARD)。下に「2048 そろえば」「2048 できるまで」と 書く (「20」は 背景の 数字、残りは スプライト。背景の かなの あきが ない ため)。「スタートで はじめる」「セレクトで…」は 2・3 行 下げた。EASY は 列の「2048」が そろっても クリア、HARD は 2048 の タイルを 作るまで (リーチも 列の「2048」も 出さない)。盤の 右上に モードを 出します。
- 手数を 数えて、盤の 上に「てすう」と 出します (スプライト)。
- 効果音: 動かした とき (上・下・左・右で ちがう 音) と 合わさった とき (数が 大きいほど 高い 音)。元の FamiTone2 の 効果音の 機能を オンに して 使います (`FT_SFX_ENABLE`、2 本)。かくした NEW の スプライトは、元の 左上 (0,0) ではなく 画面の 外 (y 240) に 置きます。
- 元の 版は、2048 が できても 盤が ぜんぶ うまるまで クリアに なりません でした (`check_state()` が 空きを 先に 見る)。2048 が できたら すぐ クリアに なる ように 直しました。
- 足した コードで 16K に 入らないので、ROM を 32K (NROM-256) に しました。

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の コミット `d0b2841` を そのまま)。`original/2048.nes` は 元の ROM |
| `ja/2048_ja.nes` | 日本語版の ROM |
| `ja/2048_ja.py` | 元の ソースから 日本語版を 作る スクリプト (訳した 文と 足した C の コードも この 中) |
| `ja/kana8.json` | かなの 字形 (8×8) |
| `ja/2048_mod.nes` | 英語の 改造版の ROM (同じ 動きを 足して、文は 英語の まま。作者の 確認用) |

## 作り方

cc65 (https://github.com/cc65/cc65) が 要ります。

```
CC65=/path/to/cc65 python3 ja/2048_ja.py ja/2048_ja.nes
CC65=/path/to/cc65 MOD_LANG=en python3 ja/2048_ja.py ja/2048_mod.nes   # 英語の 改造版
```

`original/` を 一時 フォルダに 写して `2048.c` (文・パレット・足した 動き)・`2048.chr`・`2048.cfg`・`crt0.s` を 書きかえ、cc65 で 作ります。`original/` は 変えません。

## English (for the author)

`ja/2048_mod.nes` is an unofficial English mod built from the same script (`MOD_LANG=en python3 ja/2048_ja.py`). The text stays in English; it adds the same things as the Japanese version:

- Tiles slide one cell at a time, with a white arrow in front of each moving tile. Merging tiles overlap by half, shine white, and the number goes up while they shine. New tiles slide in from outside the board.
- The game is cleared as soon as a 2048 tile exists. In the original, `check_state()` returns `NO_CHANGE` while there are empty cells, before it looks for the 2048 tile, so the win only came when the board was full.
- A move counter ("MOVES") above the board.
- Modes on the title screen (D-pad): HARD (default) = make a 2048 tile. EASY = a line reading 2, empty, 4, 8 ("2048") also clears; with 3 of those in place, "REACH" appears and their frames blink.
- Sound effects through FamiTone2's own SFX code (`FT_SFX_ENABLE`, 2 streams): a sound per direction and a chime on merges.
- The cleared tile (and in EASY the line) blinks with its frame until START.
- The ROM is 32K (NROM-256) because of the added code. The game rules in `move()` are unchanged.

## ライセンス

元の ゲームは **Unlicense** (パブリックドメイン) です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
