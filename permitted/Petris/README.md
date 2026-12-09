# Petris 日本語版 (非公式)

NES の 犬を なでる パーティーゲーム **Petris** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Petris** — 作者 **Mark T. Tomczak** さん
  - ソース: https://github.com/fixermark/petris
  - ライセンス: MIT ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 作者の Mark さんは、GitHub の プルリクエストで 訳を 元の リポジトリに 置く ことも できると 言って くれました。出すか どうかは あとで 決めます (まだ 出して いません)。
- 遊ぶ: https://8bit-hub.satoru.net/run/petris_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `cb90ba4` を そのまま)。ライセンスは `original/LICENSE` |
| `original/petris.nes` | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ) |
| `ja/petris_ja.nes` | 日本語版の ROM |
| `ja/petris_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/petris_ja.py ja/petris_ja.nes
```

元の ROM (`original/petris.nes`、md5 `b754413869109ce548805e87297b90d1`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 「Pet!」は 絵の タイル 4 まい ($EB〜$EE) なので、同じ タイルに 「なでて!」を 描きなおす
- 題の 画面: © の 行を 書く 手続きと 消す 手続きの あとに、「にほんごばん (ひこうしき)」を 書く / 消す 小さな 手続きを PRG の 空き ($BF00〜) に 置く。
  消すのは 元と 同じ VBlank の 中なので、フレームの 数は 元と 同じです。RAM は 使いません
- かなの 字形は、パターン表 0 の 空いて いて どの 画面でも 使わない タイル ($D0〜) に 置く

「Press A!」「Player ? wins!」は やさしい 英語なので そのままです。ロゴ (Petris) と 「©2020 Mark T Tomczak」も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Pet! | なでて! |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **MIT ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ MIT ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Petris — Japanese version (unofficial)

A Japanese (kana) version of the NES dog-petting party game **Petris** by **Mark T. Tomczak**
(https://github.com/fixermark/petris, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.
Mark also offered to host a translation in the original repository through a GitHub pull request; whether to send one is a later decision (none has been opened).

- `original/` holds the author's source at the latest commit (`cb90ba4`), including the original ROM `petris.nes`.
- `ja/petris_ja.py` patches the original ROM into the Japanese one: `python3 ja/petris_ja.py ja/petris_ja.nes`.
  The "Pet!" tiles ($EB–$EE) are redrawn as 「なでて!」 (Misaki font, `ja/kana8.json`), and a small routine in free PRG space ($BF00–)
  chained after load_copyright / clear_copyright writes and clears 「にほんごばん (ひこうしき)」 on the title screen
  (cleared in the same vblank as the original, so frame timing is unchanged; no RAM used).
  "Press A!" and "Player ? wins!" stay in English (easy words), as do the logo and the copyright line. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/petris_ja .
