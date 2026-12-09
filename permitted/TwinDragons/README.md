# Twin Dragons 日本語版 (非公式)

NES の アクション ゲーム **Twin Dragons** (しさくばん / prototype) を、かなの 日本語に した 版です。

- 元の ゲーム: **Twin Dragons** — 作者 **Antonio Montes (Garydos)** さん
  - ソース: https://github.com/Garydos/twin-dragons-nes
  - ライセンス: プログラムは zlib ライセンス (`LICENSE`)。絵・音楽などの ライセンスは 下を 見て ください
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/twindragons_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `bcf27d0` を そのまま)。ライセンスは `original/LICENSE` |
| `original/twindragons.nes` | 元の ROM (`original/bin/twin_dragons.nes` と 同じ もの) |
| `ja/twindragons_ja.nes` | 日本語版の ROM |
| `ja/twindragons_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/twindragons_ja.py ja/twindragons_ja.nes
```

元の ROM (`original/twindragons.nes`、md5 `21f199439f88369526b9f01268c0ec5a`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
元の ソースは Millfork で 書かれて いるので、ソースから 作りなおさず、ROM を 直接 書きかえて います。

- 題の 画面: 1 字ずつ 書く コードを、表を 読んで 書く 小さな ループに 書きかえ、かなの 文を 書く
- 「LEVEL 1」を 「ステージ 1」に する
- かなの 字形は、背景の タイルの 空いて いる 場所に 置く (ステージで 使う タイルは さわらない)

## 訳した 文

| 元 | 日本語 |
|---|---|
| TWIN DRAGONS | ツイン ドラゴンズ (下に TWIN DRAGONS も のこす) |
| ART @SURT | え ©SURT |
| SFX @SHIRU | こうかおん ©SHIRU |
| MUSIC & DESIGN @GARYDOS | おんがく・デザイン ©GARYDOS |
| CODE RELEASED UNDER ZLIB LICENSE | プログラムは ZLIB ライセンス |
| ALPHA VERSION | アルファばん |
| PRESS START | スタートを おしてね |
| LEVEL 1 | ステージ 1 |
| (足した 文) | にほんごばん (ひこうしき) |

作者や なかまの 名前は そのままです。

## ライセンス

- プログラム: **zlib ライセンス** (`LICENSE`)。この 日本語版の スクリプトも 同じ zlib ライセンスです
- 絵の 一部: surt さん (https://opengameart.org/content/twin-dragons)、CC-BY 3.0
- 音楽: Garydos さん、CC BY 4.0。`famitone5.0` の 中の 音楽と 効果音の `twin_dragons_sfx.ftm` は Shiru さん (all rights reserved)。くわしくは `original/README.md`
- かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます

---

# Twin Dragons — Japanese version (unofficial)

A Japanese (kana) translation of the NES platformer prototype **Twin Dragons** by **Antonio Montes (Garydos)**
(https://github.com/Garydos/twin-dragons-nes). Code is under the zlib license; some art is by surt (CC-BY 3.0),
music by Garydos (CC BY 4.0) and some music/SFX by Shiru (see `original/README.md`).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.

- `original/` holds the author's source at the latest commit (`bcf27d0`) and the original ROM.
- `ja/twindragons_ja.py` patches the original ROM into the Japanese one: `python3 ja/twindragons_ja.py ja/twindragons_ja.nes`.
  It rewrites the title screen (the per-character write code is replaced by a small table-driven loop), changes "LEVEL" to "ステージ",
  and puts the kana glyphs (Misaki font, `ja/kana8.json`) into unused background tiles. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/twindragons_ja .
