# Air Hockey 日本語版 (非公式)

NES の エアホッケー **Air Hockey** を、かなの 日本語に した 版です。

- 元の ゲーム: **Air Hockey** — 作者 **Brandon Thacker** さん (おんがく・こうかおん: Grayson Solis さん)
  - ソース: https://github.com/BThacker/nes_air_hockey_public
  - ライセンス: MIT ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://emu.satoru.net/run/airhockey_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `42a70d5` を そのまま)。ライセンスは `original/LICENSE` |
| `original/airhockey.nes` | 元の ROM (8BIT-HUB で 使って いる もの、REV1A)。ソースは NESFab 1.8 で `air_hockey_rev1A.nes` を 作る しくみですが、NESFab は ここに ないので、同じ ROM に なるかは 確かめて いません |
| `ja/airhockey_ja.nes` | 日本語版の ROM |
| `ja/airhockey_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/airhockey_ja.py ja/airhockey_ja.nes
```

元の ROM (`original/airhockey.nes`、md5 `a54d650449a987f389cad8ac4da3c90e`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- メニューの 文は 8×8 の タイルの 表なので、同じ 場所に かなの タイル番号を 書く
- スプライトの 文 (はんそく・やめる・もういちど・ゴール!!・リプレイ) は、スプライトの 数を かえずに、タイルと 位置だけ 書きかえる
- 題の 画面の 名前表 (RLZ) を ほどいて 「にほんごばん (ひこうしき)」を 足し、もどす。元の 場所には 入らないので PRG の 空き ($FE00〜) に 置いて、ポインタを 直す
- かなの 字形は、背景と スプライトの 空いて いて 使わない タイルに 置く。英字・数字は 元の ゲームの 字を 使う

ロゴ (AIR HOCKEY)、「© 2025 BLT GAMES」、REV1A は そのままです。
かんたんな 英語 (1 PLAYER・2 PLAYER・SCORE・3/5/7 GOALS・EASY/NORMAL/HARD・COLOR と 色の 名前・PAUSED・GAME OVER・DEMO) は、そのまま 読めるので 英語の ままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| THEME | コート |
| ARCADE / SPACE / RETRO | アーケード / うちゅう / レトロ |
| SKILL | つよさ |
| EXIT GAME | ゲームを やめる |
| REMATCH | もういちど |
| TRAP!! (円ばんを 止めすぎた とき) | はんそく! |
| GOAL!! | ゴール!! |
| REPLAY | リプレイ |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **MIT ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ MIT ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Air Hockey — Japanese version (unofficial)

A Japanese (kana) translation of the NES game **Air Hockey** by **Brandon Thacker**
(https://github.com/BThacker/nes_air_hockey_public, MIT license; music and sound effects by Grayson Solis).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.

Copyright (c) 2025 Brandon Thacker. See `LICENSE`.

- `original/` holds the author's source at the latest commit (`42a70d5`) and the original ROM used on 8BIT-HUB (REV1A).
  The source builds `air_hockey_rev1A.nes` with NESFab 1.8; NESFab is not included, so a byte-for-byte rebuild was not checked.
- `ja/airhockey_ja.py` patches the original ROM into the Japanese one: `python3 ja/airhockey_ja.py ja/airhockey_ja.nes`.
  Menu text tables are rewritten in place with kana tiles (Misaki font, `ja/kana8.json`, in unused tiles);
  sprite messages (EXIT GAME → ゲームを やめる, REMATCH → もういちど, TRAP!! → はんそく!, GOAL!! → ゴール!!, REPLAY → リプレイ) keep the same sprite count; the RLZ title nametable gets
  「にほんごばん (ひこうしき)」 and is moved to free PRG space at $FE00. Gameplay is unchanged.
  The logo, "© 2025 BLT GAMES", REV1A and simple English words (PLAYER, SCORE, GOALS, EASY/NORMAL/HARD, colors, PAUSED, GAME OVER, DEMO) are kept.
- Play it at https://emu.satoru.net/run/airhockey_ja .
