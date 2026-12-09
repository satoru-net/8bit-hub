# Linear Collision 日本語版 (非公式)

NES の めいろの アクション **Linear Collision** (Photon in a Gauntlet of Doom) に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Linear Collision** — 作者 **Bryan McClain** さん (ComprosoftCEO)
  - ソース: https://github.com/ComprosoftCEO/LinearCollision
  - ライセンス: GNU GPL v3 (`LICENSE`)
- この 日本語版は、作者から 2026-12-10 に 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- GPL v3 なので、日本語版の ソース (`ja/source/`) も いっしょに 置いて います。日本語版も GPL v3 です。
- 遊ぶ: https://8bit-hub.satoru.net/run/linearcollision_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `c8cb8af` を そのまま)。ライセンスは `original/LICENSE` |
| `original/Main.nes` | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ) |
| `ja/source/` | 日本語版の ソース (元の ソースを 書きかえた もの、GPL v3)。組むのに いる ファイルだけ (Utilities と NESASM3.exe は `original/` に ある) |
| `ja/linearcollision_ja.nes` | 日本語版の ROM |
| `ja/linearcollision_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

どちらでも 同じ ROM (md5 `2bc1bccc5e95944fafa267d88c3f04cf`) が できます。

```
python3 ja/linearcollision_ja.py ja/linearcollision_ja.nes
```

```
cd ja/source && nesasm Main.asm      # NESASM 3.1 (Windows は NESASM3.exe、元の compile.bat / compile.sh)
```

スクリプトは 元の ROM (`original/Main.nes`、md5 `38c7e1e370d2ec0dad835154e873c9d9`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
元の ソースを NESASM 3.1 で 組むと、元の ROM と 同じ バイトに なる ことも 確かめました。

- 題の 画面の データ (TitleData、「回数, タイル」の ならび) を 日本語に した もの (`ja/source/Data/TitleDataJA.asm`) を
  バンク 0 の 空き ($9C00〜) に 置き、ShowTitle が それを 読む ように した (`Main.asm`、`Scripts/Title.asm`)
- かなの 字形を `Graphics.chr` の 空いて いて 使わない タイル ($BB〜$CF、$6A〜$6F、$9F、$FB) に 足した。
  CHR の 後ろ 4K は ぜんぶ 空き ですが、背景も スプライトも 前 4K を 使うので、前 4K の 空き 32 まいの うち 29 まいを 使います
- 書きかえた ところには `(Japanese version)` と 書いて あります

ロゴ (LINEAR COLLISION)・「© COMPROSOFT 2016」・始めの 「COMPROSOFT:\> PRESENTS」と、やさしい 英語の
「LEVEL」「TIME」「READY」 は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| PHOTON IN A / GAUNTLET OF DOOM | ひかりの つぶ / きけんな めいろへ! |
| PRESS START... | スタートで はじめる |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **GNU GPL v3** です (`LICENSE`)。日本語版の ソース・ROM・スクリプトも GPL v3 です。
2026-12-10 に 日本語版の ために 書きかえました (8BIT-HUB)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Linear Collision — Japanese version (unofficial)

A Japanese (kana) version of the NES maze game **Linear Collision** by **Bryan McClain** (ComprosoftCEO)
(https://github.com/ComprosoftCEO/LinearCollision, GNU GPL v3).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
As required by the GPL, the modified source is included in `ja/source/` (modified 2026-12-10; changed places are marked `(Japanese version)`).
The Japanese version is also licensed under the GNU GPL v3.

- `original/` holds the author's source at the latest commit (`c8cb8af`) including the ROM `Main.nes`
  (identical to the one on 8BIT-HUB; NESASM 3.1 rebuilds it byte for byte).
- `ja/source/` builds the Japanese ROM with NESASM 3.1 (`nesasm Main.asm`). Changes: `Data/TitleDataJA.asm` (new title screen data,
  placed at $9C00 in free space of bank 0), `Main.asm` (includes it), `Scripts/Title.asm` (loads it), `Graphics.chr` (kana glyphs in unused tiles
  $BB–$CF, $6A–$6F, $9F, $FB of the first 4K, which both background and sprites use).
- `ja/linearcollision_ja.py` makes the same ROM by patching the original: `python3 ja/linearcollision_ja.py ja/linearcollision_ja.nes`.
- Translated: the subtitle, "PRESS START..." and an added 「にほんごばん (ひこうしき)」 line. The logo, the copyright line, the Comprosoft intro,
  LEVEL, TIME and READY stay as they are. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/linearcollision_ja .
