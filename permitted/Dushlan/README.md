# Dúshlán 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の 落ち物 パズル **Dúshlán** を、かなの 日本語に した 版です。

- 元の ゲーム: **Dúshlán** — 作者 **Peter McQuillan** さん (おんがく・こうかおん: Teuthida さん)
  - ソース: https://github.com/soiaf/Dushlan
  - 作者が 元の ゲームに つけた ライセンス: BSD 3 条項 ライセンス (`LICENSE`)。音の エンジン ggsound (Derek Andrews さん) は The Unlicense (`original/ggsound_UNLICENSE.txt`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/dushlan_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa](https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa) (日本語版などを 作る ときに 使った 版、2017-03-22)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/soiaf/Dushlan original
    git -C original checkout ff9f8646e3d968185942fe6c91bd7e9da574c7fa

元の ROM は この 中の `dushlan.nes` です (md5 `562731c16429c8948fe4b40072db1903`)。

The author's original source is **not included here**. See the author's GitHub (link above, commit `ff9f864`). Where this README says `original/`, it means a local copy made with the commands above; the original ROM is `dushlan.nes` in it.

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `ff9f864` を そのまま)。ライセンスは `original/license.txt` |
| `original/dushlan.nes` (ここには ありません) | 元の ROM (ソースに 入って いる もの) |
| `ja/dushlan_ja.nes` | 日本語版の ROM |
| `ja/dushlan_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/dushlan_ja.py ja/dushlan_ja.nes
```

元の ROM (`original/dushlan.nes`、md5 `562731c16429c8948fe4b40072db1903`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 文 (メニュー・レベルの 名前・せつめい など) は、元と 同じ 場所に かなの タイル番号を 書く (どれも 元より 短い)
- SAVED・SCORE・GHOST・LINES・BOMBS・Off は 絵の タイルなので、同じ タイルに かなを 描きなおす。HIGH・NEXT は 名前表の 字を 書きかえる
- YOU WIN の ブロックの 大きな 字を、ブロックで 描いた かな 「ゲーム クリア!」に する。GAME OVER の 大きな 字は 元の 英語の まま。
  画面を 消した すぐ あとに 書き、元の ロゴを 書いて いた 所では 同じ フレーム 数 (10) だけ 待つ ので、時間の ながれは 元と 同じです
- 題の 画面を 消した すぐ あとに 「にほんごばん (ひこうしき)」を 書く 小さな 手続きを、PRG の さいごの 空き ($FE37〜) に 置く
- かなの 字形は、パターン表 0 の 空いて いる タイルに 置く。英字・数字・記号は 元の ゲームの 字を 使う

作者の ロゴ (DÚSHLÁN)、「(c)2016 Peter McQuillan」、はじめの イカの 絵 (Music by Teuthida) は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Music and sounds by Teuthida | おんがく・こうかおん: Teuthida |
| Start Game | ゲーム スタート |
| Difficulty (Normal) / (Hard) | むずかしさ (ふつう) / (むずかしい) |
| Drop Method (Full) / (While Held) / (Mixture) | おとしかた (いっきに) / (おしている あいだ) / (りょうほう) |
| In Game Music (Theme A/B/C) / (Off) | ゲームの おんがく (きょく A/B/C) / (なし) |
| Controls (Down=Drop) / (Down=Spin) | そうさ (した=おとす) / (した=まわす) |
| LEVEL 01 | レベル 01 |
| HIGH | ハイスコア |
| SCORE | スコア |
| SAVED | キープ |
| NEXT | つぎ |
| GHOST On / Off | めじるし オン / オフ |
| LINES | ライン |
| BOMBS | ばくだん |
| LEFT | のこり |
| PAUSED | ポーズ |
| 1 - Nice and Easy | 1 - のんびり いこう |
| 2 - Spice it up | 2 - スパイスを ちょっと |
| 3 - G'day Mate | 3 - さかさまの せかい |
| 4 - Shooting Star | 4 - ながれぼし |
| 5 - More Stars | 5 - もっと ながれぼし |
| 6 - Tick Tock | 6 - チクタク |
| 7 - Countdown | 7 - カウントダウン |
| 8 - Sliding Floor | 8 - すべる ゆか |
| 9 - Mix it up | 9 - ごちゃまぜ |
| 10 - Rising Fall | 10 - のぼる ゆか |
| DEFUSE ALL THE BOMBS / BEFORE TIME RUNS OUT | じかんが なくなる まえに / ばくだんを ぜんぶ とめよう |
| REACH YOUR TARGET LINES / BEFORE YOUR PIECES RUN OUT | ブロックが なくなる まえに / きめられた かずの ラインを けそう |
| YOU WIN (ブロックの 字) | ゲーム クリア! (ブロックの 字) |
| CONGRATULATIONS | おめでとう! |
| NEW HIGH SCORE | あたらしい ハイスコア |
| (足した 文) | にほんごばん (ひこうしき) |

レベル 3 は ブロックが 上へ おちる 面 (オーストラリアの あいさつ 「G'day Mate」 = 地球の うら) なので 「さかさまの せかい」に しました。

## ライセンス

元の ゲームは **BSD 3 条項 ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
音の エンジン ggsound は The Unlicense です。かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Dúshlán — Japanese version (unofficial)

A Japanese (kana) translation of the NES falling-block puzzle **Dúshlán** by **Peter McQuillan**
(https://github.com/soiaf/Dushlan, BSD 3-Clause license; music and sounds by Teuthida; ggsound engine by Derek Andrews, The Unlicense).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.

Copyright (c) 2016 Peter McQuillan. All rights reserved. See `LICENSE` for the redistribution conditions and disclaimer.
The name of the author is not used to endorse or promote this translation.

- `original/` (not included here) holds the author's source at the latest commit (`ff9f864`) and the original ROM.
- `ja/dushlan_ja.py` patches the original ROM into the Japanese one: `python3 ja/dushlan_ja.py ja/dushlan_ja.nes`.
  The text strings are rewritten in place as kana tile numbers (Misaki font, `ja/kana8.json`, in unused tiles);
  the SAVED/SCORE/GHOST/LINES/BOMBS/Off label tiles are redrawn in kana; HIGH/NEXT are changed in the RLE nametable;
  the YOU WIN block logo becomes block-drawn katakana (the GAME OVER logo stays in English) (drawn while the screen is off, then the same 10 frames are waited,
  so timing is unchanged); and a small routine in the free PRG space ($FE37–) writes 「にほんごばん (ひこうしき)」 on the title screen.
  Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/dushlan_ja .
