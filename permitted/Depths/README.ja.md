# Depths 日本語版 (非公式)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

NES の ゲーム **Depths** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Depths** — 作者 **Sarah Parker** さん (IGW Games)
  - ゲームの サイト: https://depths.nes.science
  - ソース: https://github.com/potatolain/depths (branch `release`、コミット `301b3be`)
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- **ちゅうい**: この ゲームは じさつ (きえたい きもち) を あつかって います。元の ゲームと 同じく、はじめの 画面に その ことを 書いて あります。

遊ぶ: https://8bit-hub.satoru.net/run/depths_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00](https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00) (日本語版などを 作る ときに 使った 版、2024-02-08)

下の 説明に 出て くる [`original/`](original/) は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ
    git clone https://github.com/potatolain/depths original
    git -C original checkout 301b3be4d9f681545907c0bae76916cde70afe00

元の ROM (md5 `22346d1c733dd6ce1ea53a992a7aaa37`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/depths.nes` に 置きます。

## 中身

| 場所 | 何か |
|---|---|
| [`original/`](original/) (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の `release` の いちばん 新しい コミット `301b3be` を そのまま)。ライセンスは `original/LICENSE` |
| `original/depths.nes` (ここには ありません) | 元の ROM (サイトの 「Rom Download」 の `ld44.latest.nes`) |
| `ja/depths_ja.nes` | 日本語版の ROM |
| [`ja/depths_ja.py`](ja/depths_ja.py) | 元の ROM から 日本語版を 作る スクリプト (訳した 文も ぜんぶ この 中) |
| [`ja/kana8.json`](ja/kana8.json) | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/depths_ja.py ja/depths_ja.nes
```

元の ROM (`original/depths.nes`、md5 `22346d1c733dd6ce1ea53a992a7aaa37`、MMC1、PRG 128K / CHR 128K) の 文字の データと 絵だけを 書きかえます。
プログラムの コードは、上の 「Stamina」「Preservers」 を 書く ところの 数字 (タイルの 番号) 12 バイト だけ 変えます。何度 作っても 同じ ROM に なります (md5 `bf2a6d4d4bc1a572fe8c870200751867`)。

- 文字の 絵 (CHR バンク 7 と 8) の うち、題の 画面と さいごの 「ありがとう」 画面が 使わない タイル 78 まいに かなを 置く (77 まい 使用)
- 会話は 元と 同じ 「30 字 × 3 行」 で、ページの 数も 元と 同じ (A を おす 回数が 同じ)。入らない 文は 同じ バンクの 空きに 置き、ポインタ表を 書きかえる
- 文の 画面 (RLE) は ほどいて 書きかえ、同じ 形式で つめなおす (どれも 元の 大きさに 入った)
- 元の ゲームは ゲームオーバーの とき、会話の バンクを つないだ まま 音の ドライバを 初期化し、文字の バイトを 読んで しまう。音と RAM を 元と 同じに するため、その あたり (bank 4 `$8540〜$863F`) の バイトは 変えない
- 上の 「スタミナ」「うきわ」: ゲーム中の 絵 (CHR バンク 5 と 6) の 空いた タイル `7C〜7F`・`BC〜BE` に かなを 置き、HUD を 書く コード (bank 2) の タイル番号を その タイルに 変える。元の 英字の タイルは 変えない。この タイルを えらんだ わけ: 元の ゲームは 画面を 描いて いる さいちゅうに `$2007` を 読む ことが あり、その とき PPU が さして いる 絵の バイトが 音の 状態に 入る。`7C〜7F`・`BC〜BE` は その とき さす ことの ない 場所なので、音と RAM が 元と 同じに なる

英語の まま の もの: ロゴ・見出しの 「Depths」、URL、作者名と Copyright、「- Paused -」、
人・作品の 名前 (Anna Borges、Chloe Price、Final Fantasy 9 など)、本の 名前、アメリカの 相談先の 名前と 番号、デバッグ用の エラー画面。

## 訳した 文 (おもな もの)

| 元 | 日本語 |
|---|---|
| Peaceful Game / Normal Game | のんびり / ふつう |
| (足した 文) | にほんごばん (ひこうしき) |
| The world is silent, aside from the sound of breaking waves. … | せかいは しずかだ。きこえるのは くだける なみの おと だけ。… |
| Note / This game makes references to suicide. | ちゅうい / この ゲームには じさつに ふれる ないようが あります。 |
| I'm in the middle of the ocean / I have to stay afloat... | うみの まんなかに いる。/ うかんで いなくちゃ... |
| Huh? This live preserver has a small bottle of pills on it. | あれ? この うきわに、くすりの ちいさな びんが ついてる。 |
| Stay afloat, human! | しずまないでね、にんげんさん! |
| This driftwood has a pattern like a book on it... | この りゅうぼくには ほん みたいな もようが ある... |
| I found myself starting to drift to the bottom of the ocean... | わたしは うみの そこへ しずみかけて いた... |
| passing away in an unexpected accident (ほか 9 つ) | おもいがけない じこで なくなる こと。(ほか 9 つ) |
| But no, I can't give up this easily! | でも だめだ。こんなに かんたんに あきらめる もんか! |
| You find a raft in the middle of the ocean. … | うみの まんなかで いかだを みつけた。… |
| Game Design, Music + Art / Inspired by a post by | ゲームの せっけい,おんがく,え / もとに なった きじを かいた ひと |
| Read the article: / A few life preservers: / In case you need one. | きじを よむ: / いくつかの うきわ: / ひつような ときの ために。 |
| Thank You / For Playing! | あそんで くれて / ありがとう! |
| Stamina / Preservers (上の 表示) | スタミナ / うきわ |

会話 (35 こ) と 画面 (10 まい) の 全文は [`ja/depths_ja.py`](ja/depths_ja.py) に あります。

## ライセンス

元の ゲームは **MIT ライセンス** です ([`LICENSE`](LICENSE)、作者が 決めた もの)。権利は すべて 元の 作者に あります。使う ときは、この ライセンスに したがって ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
