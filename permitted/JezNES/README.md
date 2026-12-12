# JezNES 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の 陣取りパズル **JezNES** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **JezNES** — 作者 **Taylor Woll** さん
  - ソース: https://github.com/boingoing/jeznes
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に 翻訳の 許可を もらって 作りました (メールの 返事は 2026-12-09)。元の 作者とは 関係の ない、非公式の 訳です。
- 作者の Taylor さんは、日本語を ビルドの 切りかえとして 足す プルリクエストなら 受けると 言って くれました。
  その 下書きを `ja/upstream-pr/` に 置きました (まだ 出して いません)。
- 遊ぶ: https://8bit-hub.satoru.net/run/jeznes_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4](https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4) (日本語版などを 作る ときに 使った 版、2023-08-21)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/boingoing/jeznes original
    git -C original checkout 6554ee4d5819852aaea0806705e050e8a76d66c4

元の ROM (md5 `5d6baca880b0b8067bbf2973c5af909b`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/jeznes.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `6554ee4`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/jeznes.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (いちばん 新しい リリース `v0.4.0-alpha`、コミット `6554ee4` = main)。ライセンスは `original/License.txt` |
| `original/jeznes.nes` (ここには ありません) | 元の ROM (作者の v0.4.0-alpha の リリースの jeznes.nes、そのまま) |
| `ja/jeznes_ja.nes` | 日本語版の ROM |
| `ja/jeznes_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |
| `ja/upstream-pr/` | 作者の リポジトリ (master `6554ee4`) に 「日本語の ビルド」を 足す パッチと、PR の 説明の 下書き |

## 作り方

```
python3 ja/jeznes_ja.py ja/jeznes_ja.nes
```

元の ROM (`original/jeznes.nes`、md5 `5d6baca880b0b8067bbf2973c5af909b`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `7f35786cad4b1fa1affe12090d79923a` です。
(2026-12-10 に 元を v0.3.0-alpha から v0.4.0-alpha に かえて 作りなおしました。画面の 文字は 同じ です)

- 4 つの 画面 (題・あそぶ 画面・レベル クリア・ゲーム オーバー) は neslib の RLE で ちぢめた 名前表です。
  ほどいて 文字を 書きかえ、ちぢめなおして PRG の 空き ($E000〜) に 置き、読む 場所 (lda #< / ldx #>) を 向けなおします
- かなの 字形は、背景の パターン表の 空いて いて 使わない タイル ($C0〜$DF) に 置きます
- 数字を 書く 場所は 元と 同じ なので、プログラムは 変えて いません。RAM も 使いません

「1 PLAYER」「2 PLAYERS」「LEVEL」「SCORE」「GAME OVER」「PAUSE!」は やさしい 英語なので そのままです。
ロゴ (JEZ NES) と 「© 2023 BOINGOING」も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| CLEAR% | けした% |
| LIVES | のこり |
| TARGET | もくひょう |
| COMPLETE! | クリア! |
| LIFE BONUS | のこり ボーナス |
| CLEAR BONUS | けした ボーナス |
| CONTINUE | つづける |
| RETRY | もういちど |
| QUIT | やめる |
| (足した 文) | にほんごばん (ひこうしき) |

## 作者への パッチ (`ja/upstream-pr/`)

- `jeznes-japanese-build-option.patch`: master (`6554ee4`、v0.4.0-alpha) に `git apply` で あてる。
  `cmake -DJEZNES_JAPANESE=ON` (または `compile.bat ja`) で `jeznes_ja.nes` が できる。オフの ときの ROM は 元と 1 バイトも 変わらない
- 上流に 入れば 作者の 版に なるので、題の 画面は 「にほんごばん」 だけ (「(ひこうしき)」は 付けない)
- `PR.md`: PR の 題と 説明の 下書き (英語)

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# JezNES — Japanese version (unofficial)

A Japanese (kana) version of the NES puzzle game **JezNES** by **Taylor Woll**
(https://github.com/boingoing/jeznes, MIT license).
This is an unofficial translation, made with the author's permission (by email, reply of 2026-12-09; recorded 2026-12-10); it is not affiliated with the author.
Taylor said he would accept a pull request that adds Japanese as a build option; a draft is in `ja/upstream-pr/` (not opened yet).

- `original/` (not included here) holds the author's source at the latest release `v0.4.0-alpha` (`6554ee4`, same as main) and the official release ROM `jeznes.nes`.
  (Rebased from v0.3.0-alpha on 2026-12-10; the screen text is the same.)
- `ja/jeznes_ja.py` patches the original ROM into the Japanese one: `python3 ja/jeznes_ja.py ja/jeznes_ja.nes`.
  The four RLE nametables (title, playfield HUD, level up, game over) are unpacked, given kana text, repacked into free PRG space ($E000–)
  and re-pointed; kana glyphs (Misaki font, `ja/kana8.json`) go into unused background tiles $C0–$DF. No code or RAM changes.
  Simple English (1 PLAYER, 2 PLAYERS, LEVEL, SCORE, GAME OVER, PAUSE!), the logo and the copyright line stay as they are.
- `ja/upstream-pr/` holds a patch for upstream `main` (`6554ee4`) adding a `JEZNES_JAPANESE` CMake option / `compile.bat ja`,
  and a PR description draft. With the option off the ROM is unchanged.
- Play it at https://8bit-hub.satoru.net/run/jeznes_ja .
