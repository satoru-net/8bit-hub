# openNES Pong 日本語版 (非公式)

NES の ピンポン ゲーム **openNES Pong** を、かなの 日本語に した 版です。

- 元の ゲーム: **openNES Pong** — 作者 **Sebastian Dine** さん
  - ソース: https://github.com/sebastiandine/openNES-Pong
  - ライセンス: zlib ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-09 に メールで 日本語版の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- ゲーム制作の ご依頼: retrogaming@sebastiandine.com / For game development commissions: retrogaming@sebastiandine.com
- 遊ぶ: https://8bit-hub.satoru.net/run/openpong_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `f0da007` を そのまま)。ライセンスは `original/LICENSE` |
| `original/openpong.nes` | 元の ROM (8BIT-HUB で 使って いる もの。`original/build/pong.nes` とは ビルドが ちがいます) |
| `ja/openpong_ja.nes` | 日本語版の ROM |
| `ja/openpong_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/openpong_ja.py ja/openpong_ja.nes
```

元の ROM (`original/openpong.nes`、md5 `d38c1ff2e7ed9979f93b04efa7541aa6`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 3 つの 画面 (題・ゲーム・かち) の 名前表 (RLE) を ほどいて、英語の 文字を かなに 書きかえ、RLE に もどす。
  長く なった ものは PRG の 空き ($F000〜) に 置いて、ポインタを 直す
- かなの 字形は、背景の タイルの 空いて いる 場所 ($C0〜) に 置く。英字・数字は 元の ゲームの 字を 使う
- かちの 画面の 「A」「B」は 元の コードが 書くので、その 前後に 「プレイヤー」「の かち!」を ならべる

ロゴ (openNES PONG) と 「Sebastian Dine,2017」は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Player A vs. CPU | プレイヤーA たい CPU |
| Player A vs. Player B | プレイヤーA たい プレイヤーB |
| PLAYER A: / PLAYER B: | プレイヤーA: / プレイヤーB: |
| PLAYER A WINS! / PLAYER B WINS! | プレイヤーAの かち! / プレイヤーBの かち! |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **zlib ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ zlib ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# openNES Pong — Japanese version (unofficial)

A Japanese (kana) translation of the NES game **openNES Pong** by **Sebastian Dine**
(https://github.com/sebastiandine/openNES-Pong, zlib license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.
This is an altered version of the original software.

For game development commissions: retrogaming@sebastiandine.com

- `original/` holds the author's source at the latest commit (`f0da007`) and the original ROM used on 8BIT-HUB
  (a different build from `original/build/pong.nes`).
- `ja/openpong_ja.py` patches the original ROM into the Japanese one: `python3 ja/openpong_ja.py ja/openpong_ja.nes`.
  It unpacks the RLE nametables (title, game, win screen), replaces the English text with kana (Misaki font, `ja/kana8.json`)
  in unused background tiles, and repacks them (moved to free PRG space at $F000 when larger). Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/openpong_ja .
