# openNES Snake 日本語版 (非公式)

NES の ヘビの ゲーム **openNES Snake** を、かなの 日本語に した 版です。

- 元の ゲーム: **openNES Snake** — 作者 **Sebastian Dine** さん
  - ソース: https://github.com/sebastiandine/openNES-Snake
  - ライセンス: zlib ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-09 に メールで 日本語版の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- ゲーム制作の ご依頼: retrogaming@sebastiandine.com / For game development commissions: retrogaming@sebastiandine.com
- 遊ぶ: https://8bit-hub.satoru.net/run/opensnake_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `66cc333` を そのまま)。ライセンスは `original/LICENSE` |
| `original/opensnake.nes` | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/opensnake_ja.nes` | 日本語版の ROM |
| `ja/opensnake_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/opensnake_ja.py ja/opensnake_ja.nes
```

元の ROM (`original/opensnake.nes`、md5 `e52fe3cfd2c2c69382a601bc9b33956d`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 7 つの 画面 (題・5 つの ステージ・ゲームオーバー) の 名前表 (RLE) を ほどいて、英語の 文字を かなに 書きかえ、RLE に もどす。
  長く なった ものは PRG の 空き ($F000〜) に 置いて、名前表の ポインタの 表を 直す
- 「PAUSE」は 5 つの スプライトなので、タイルの 番号だけ かえて 「ポーズ」に する
- かなの 字形は、タイルの 空いて いる 場所 ($A0〜) に 置く。英字・数字は 元の ゲームの 字を 使う
- ステージの 名前表は 当たり判定にも 使われますが、かえるのは いちばん 上の 行の 文字だけで、かべ・からだの タイルでは ないので 動きは かわりません

ロゴ (openNES SNAKE) と 「SEBASTIAN DINE,2016-2017」は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| PRESS START | スタートを おしてね |
| SCORE:000/010 (ステージ 1〜5) | スコア:000/010 |
| PAUSE | ポーズ |
| GAME OVER | ゲームオーバー |
| SCORE: | スコア: |
| PRESS START TO CONTINUE | スタートで もういちど |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **zlib ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ zlib ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# openNES Snake — Japanese version (unofficial)

A Japanese (kana) translation of the NES game **openNES Snake** by **Sebastian Dine**
(https://github.com/sebastiandine/openNES-Snake, zlib license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.
This is an altered version of the original software.

For game development commissions: retrogaming@sebastiandine.com

- `original/` holds the author's source at the latest commit (`66cc333`) and the original ROM used on 8BIT-HUB.
- `ja/opensnake_ja.py` patches the original ROM into the Japanese one: `python3 ja/opensnake_ja.py ja/opensnake_ja.nes`.
  It unpacks the RLE nametables (title, five stages, game over), replaces the English text with kana (Misaki font, `ja/kana8.json`)
  in unused tiles, repacks them (moved to free PRG space at $F000 when larger, via the `levelList` pointer table),
  and changes the tile numbers of the five PAUSE sprites to 「ポーズ」. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/opensnake_ja .
