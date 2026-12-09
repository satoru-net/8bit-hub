# Snake NES 日本語版 (非公式)

NES の ヘビの ゲーム **Snake NES** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Snake NES** — 作者 **Mibi88** さん
  - ソース: https://github.com/mibi88/snake_nes
  - ライセンス: BSD 3 条項 ライセンス (`LICENSE`、元の `COPYING` と 同じ もの)
- この 日本語版は、作者から 2026-12-10 に 翻訳の 許可を もらって 作りました (BSD の 決まりを 守れば 自由に して よい、との こと)。
  元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/mibisnake_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `5c5fac5`、v.1.1 を そのまま)。ライセンスは `original/COPYING` |
| `original/snake.nes` | 元の ROM (8BIT-HUB で 使って いる もの。CHR は `snake.chr` と 同じ) |
| `ja/mibisnake_ja.nes` | 日本語版の ROM |
| `ja/mibisnake_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/mibisnake_ja.py ja/mibisnake_ja.nes
```

元の ROM (`original/snake.nes`、md5 `60aa5cd8b2e89114ff8b40e53e47e8fe`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `172aceb90140c91ce47a963f08b4eab7` です。

- 「Press START」の 文字列の 場所に 「スタートで はじめる」を 書き、書き始めの 列を 1 つ 右に して まん中に そろえる
- 題の 画面: 「v.1.1」の 文字列を PRG の 空き ($8500〜) に うつし、うしろに 空白と 「にほんごばん (ひこうしき)」を つなげる
  (読む 場所 2 か所を 向けなおす)。元と 同じ 1 回の 書きこみで 出るので、フレームの 数も 元と 同じです
- かなの 字形は、パターン表の 空いて いて 使わない タイル ($83〜) に 置く

「SNAKE」「Score:」「GAME OVER」は やさしい 英語なので そのままです。「(c) Mibi88」と 「v.1.1」も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Press START | スタートで はじめる |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **BSD 3 条項 ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ ライセンスです。
ROM を くばる ときは、`LICENSE` の 文 (Copyright (c) 2024 Mibi88 と 3 つの 条件と 保証の ない ことの 文) を いっしょに 付けて ください。
作者の 名前を 日本語版の 宣伝に 使う ことは できません (3 つめの 条件)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Snake NES — Japanese version (unofficial)

A Japanese (kana) version of the NES game **Snake NES** by **Mibi88**
(https://github.com/mibi88/snake_nes, BSD 3-Clause license; see `LICENSE`).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with or endorsed by the author.

Copyright (c) 2024 Mibi88. Redistributions must keep the copyright notice, the list of conditions and the disclaimer in `LICENSE`.

- `original/` holds the author's source at the latest commit (`5c5fac5`, v.1.1) and the original ROM `snake.nes`.
- `ja/mibisnake_ja.py` patches the original ROM into the Japanese one: `python3 ja/mibisnake_ja.py ja/mibisnake_ja.nes`.
  "Press START" becomes 「スタートで はじめる」 (written in place, start column moved by one to stay centred).
  The "v.1.1" string is moved to free PRG space ($8500) and extended with spaces and 「にほんごばん (ひこうしき)」, so the title note is written
  in the same buffer flush as before (same frame count). Kana glyphs (Misaki font, `ja/kana8.json`) go into unused tiles $83–.
  "SNAKE", "Score:", "GAME OVER", "(c) Mibi88" and "v.1.1" stay as they are. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/mibisnake_ja .
