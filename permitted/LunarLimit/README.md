# Lunar Limit 日本語版 (非公式)

NES の シューティング **Lunar Limit** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Lunar Limit** — 作者 **Pubby** さん
  - ソース: https://github.com/pubby/lunarlimit
  - ライセンス: MIT ライセンス (`LICENSE`)。音楽と 効果音は MovieMovies1 さん (CC BY 4.0)。くわしくは `LICENSE`
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/lunarlimit_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `71a3412` を そのまま)。ライセンスは `original/LICENSE.txt` |
| `original/lunarlimit.nes` | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ) |
| `ja/lunarlimit_ja.nes` | 日本語版の ROM |
| `ja/lunarlimit_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/lunarlimit_ja.py ja/lunarlimit_ja.nes
```

元の ROM (`original/lunarlimit.nes`、md5 `1949dfe158787352cf8f33c07b35ba25`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
(元の ソースには 絵の ファイル `bullets.chr` が 入って いないので、ソースから 作りなおさず、ROM を 書きかえます)

- この ゲームの 文字は ぜんぶ スプライトです。背景の タイルは ぜんぶ 絵に 使って いるので、さわりません
- 「GAME OVER」は タイル 8 まい ($6C〜$6F、$7C〜$7F) なので、同じ タイルに 「ゲーム」「オーバー」を 描きなおす
- 題の 画面: スプライトを 用意する 手続き (prepare_menu_sprites) の あとに、ロゴの 下へ 「にほんごばん」「(ひこうしき)」の
  スプライト 13 まいを 足す 小さな 手続きを PRG の 空き ($F000〜) に 置く。題の 画面の ときだけ 動きます。RAM は 使いません
- かなの 字形は、スプライトの パターン表の 空いて いて どこでも 使わない タイル ($A0〜) に 置く

ロゴ (LUNAR LIMIT)、点の 数字、パワーアップの S・B・R は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| GAME OVER | ゲーム オーバー |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **MIT ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ MIT ライセンスです。
音楽と 効果音は 元の まま (MovieMovies1 さん、CC BY 4.0)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Lunar Limit — Japanese version (unofficial)

A Japanese (kana) version of the NES shooter **Lunar Limit** by **Pubby**
(https://github.com/pubby/lunarlimit, MIT license; music and sound effects by MovieMovies1, CC BY 4.0).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.

- `original/` holds the author's source at the latest commit (`71a3412`), including the original ROM `lunarlimit.nes`.
- `ja/lunarlimit_ja.py` patches the original ROM into the Japanese one: `python3 ja/lunarlimit_ja.py ja/lunarlimit_ja.nes`.
  The "GAME OVER" sprite tiles ($6C–$6F, $7C–$7F) are redrawn as 「ゲーム」「オーバー」 (Misaki font, `ja/kana8.json`),
  and a small routine in free PRG space ($F000–), chained after prepare_menu_sprites, adds 13 sprites reading
  「にほんごばん (ひこうしき)」 under the logo on the title screen only (no RAM used; kana tiles at $A0– in the sprite pattern table).
  The logo, score digits and power-up icons stay as they are. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/lunarlimit_ja .
