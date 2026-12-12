# Depths 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の ゲーム **Depths** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Depths** — 作者 **Sarah Parker** さん (IGW Games)
  - ゲームの サイト: https://depths.nes.science
  - ソース: https://github.com/potatolain/depths (branch `release`、コミット `301b3be`)
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- **ちゅうい**: この ゲームは じさつ (きえたい きもち) を あつかって います。元の ゲームと 同じく、はじめの 画面に その ことを 書いて あります。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00](https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00) (日本語版などを 作る ときに 使った 版、2024-02-08)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/depths original
    git -C original checkout 301b3be4d9f681545907c0bae76916cde70afe00

元の ROM (md5 `22346d1c733dd6ce1ea53a992a7aaa37`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/depths.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `301b3be`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/depths.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の `release` の いちばん 新しい コミット `301b3be` を そのまま)。ライセンスは `original/LICENSE` |
| `original/depths.nes` (ここには ありません) | 元の ROM (サイトの 「Rom Download」 の `ld44.latest.nes`) |
| `ja/depths_ja.nes` | 日本語版の ROM |
| `ja/depths_ja.py` | 元の ROM から 日本語版を 作る スクリプト (訳した 文も ぜんぶ この 中) |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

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

会話 (35 こ) と 画面 (10 まい) の 全文は `ja/depths_ja.py` に あります。

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Depths — Japanese version (unofficial)

A Japanese (kana) version of the NES game **Depths** by **Sarah Parker** (IGW Games)
(https://depths.nes.science, source https://github.com/potatolain/depths, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
Content note: like the original, the game deals with passive suicidal ideation, and says so on its intro screen.

- `original/` (not included here) holds the author's source at the latest `release` commit (`301b3be`), plus the original ROM `depths.nes`
  (md5 `22346d1c733dd6ce1ea53a992a7aaa37`, the site's "Rom Download").
- `ja/depths_ja.py` patches the original ROM into the Japanese one: `python3 ja/depths_ja.py ja/depths_ja.nes`
  (reproducible, md5 `bf2a6d4d4bc1a572fe8c870200751867`). Only text data and CHR are changed, plus 12 immediate operands
  (tile numbers) in the HUD drawing code:
  - kana glyphs (Misaki font, `ja/kana8.json`) go into the 78 tiles of menu CHR banks 7/8 that neither the title art nor the final
    "Thank You" art uses (77 used);
  - dialog keeps the 30×3 box and the same page count per message; messages that do not fit in place move to free space in bank 4
    and the pointer table (in the DATA image in the fixed bank) is updated;
  - RLE screens are decoded, rewritten and re-encoded (all fit in place); game-over "fates" move to free space in bank 2;
  - the original initialises the sound driver at game over while bank 4 (dialog text) is mapped, so it reads text bytes at `$857A`
    as song data. Bank 4 `$8540–$863F` is left unchanged so sound state and RAM match the original;
  - the HUD labels "Stamina"/"Preservers" become スタミナ/うきわ: the kana go into blank tiles `$7C–$7F`/`$BC–$BE` of the gameplay
    CHR banks 5/6, and the `lda #`/`adc #` operands in `draw_hud` (bank 2 `$84B7`, `$84C1`, `$84D9–$8506`) point at them; the
    original letter tiles are untouched. Those tiles were chosen because the original sometimes reads `$2007` mid-render, and the
    byte at the PPU address of that moment ends up in the sound state; mid-render the PPU never points at these tiles (they sit at
    the "row 30–31" addresses), so sound and RAM still match. Changing other gameplay tiles made them drift in testing.
- Kept in English: the "Depths" logo/headers, URL, author name and copyright, "- Paused -", names of people and works, the US crisis line names and
  numbers, and the debug error screen.
