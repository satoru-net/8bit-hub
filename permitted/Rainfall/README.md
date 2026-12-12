# Rainfall 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の 雨つぶを 受ける ゲーム **Rainfall** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Rainfall** — 作者 **Benjamin Bossa** さん、おんがく **Thomas PONS** さん (ゲームの クレジットの 表記の まま)
  - ソース: https://github.com/bbossa/rainfall_nes
  - 作者が 元の ゲームに つけた ライセンス: CC0 1.0 (パブリック ドメイン、`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- ヨーロッパ向け (PAL) の ROM です。
- 遊ぶ: https://8bit-hub.satoru.net/run/rainfall_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301](https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301) (日本語版などを 作る ときに 使った 版、2026-03-06)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/bbossa/rainfall_nes original
    git -C original checkout 84350fd9ff4fe4e454eb5f44b4e1ace428346301

元の ROM は この 中の `bin/rainfall.nes` です (md5 `8b5ed881df58f067c1e8cb1f88e9d22d`)。

The author's original source is **not included here**. See the author's GitHub (link above, commit `84350fd`). Where this README says `original/`, it means a local copy made with the commands above; the original ROM is `bin/rainfall.nes` in it.

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `84350fd` を そのまま)。ライセンスは `original/LICENSE` |
| `original/bin/rainfall.nes` (ここには ありません) | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ。ソースから ca65 / ld65 で ビルドしても 同じ バイトに なる) |
| `ja/rainfall_ja.nes` | 日本語版の ROM |
| `ja/rainfall_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/rainfall_ja.py ja/rainfall_ja.nes
```

元の ROM (`original/bin/rainfall.nes`、md5 `8b5ed881df58f067c1e8cb1f88e9d22d`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `3caf0a8bd979c3e88803484506cee41f` です。

- 題の 画面: 「PRESS START TO BEGIN」の かわりの 文字列を PRG の 空き ($9D00〜) に 置き、読む 場所 (lda #< / lda #>) を 向けなおす。
  空白で 行 20 に 「スタートで はじめる」、行 24 に 「にほんごばん (ひこうしき)」が 出ます (画面を 止めて いる あいだに 書く)
- 点の 行の 「MAX  :」と、クレジットの 見出し 「NES Game:」「Musics  :」は 同じ 場所で 書きかえ
- かなの 字形と ( ) は、背景の パターン表の 空いて いて 使わない タイル ($80〜) に 置く

題の 「R A I N  F A L L」、「SCORE:」「S T A G E」「P A U S E」「G A M E  O V E R」は やさしい 英語 なので そのままです。
クレジットの 「C R E D I T」「R A I N F A L L」と 名前 (Benjamin BOSSA、Thomas PONS) も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| PRESS START TO BEGIN | スタートで はじめる |
| MAX (いちばん よい 点) | さいこう |
| NES Game: (クレジット) | ゲーム : |
| Musics : (クレジット) | おんがく : |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームは **CC0 1.0** (パブリック ドメイン) です (`LICENSE`)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Rainfall — Japanese version (unofficial)

A Japanese (kana) version of the NES game **Rainfall** by **Benjamin Bossa**, music by **Thomas PONS** (as credited in the game)
(https://github.com/bbossa/rainfall_nes, CC0 1.0).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author. It is a PAL ROM.

- `original/` (not included here) holds the author's source at the latest commit (`84350fd`) including the ROM `bin/rainfall.nes`
  (identical to the one on 8BIT-HUB; rebuilding the source with ca65/ld65 gives the same bytes).
- `ja/rainfall_ja.py` patches the original ROM into the Japanese one: `python3 ja/rainfall_ja.py ja/rainfall_ja.nes`.
  The title text pointer is moved to a new string in free PRG space ($9D00) that writes 「スタートで はじめる」 on row 20 and
  「にほんごばん (ひこうしき)」 on row 24 (while rendering is off). "MAX" on the score line and the credit labels are rewritten in place.
  Kana glyphs and ( ) (Misaki font, `ja/kana8.json`) go into unused background tiles $80–.
  The title "R A I N  F A L L", SCORE, STAGE, PAUSE, GAME OVER, the CREDIT heading and the names stay as they are. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/rainfall_ja .
