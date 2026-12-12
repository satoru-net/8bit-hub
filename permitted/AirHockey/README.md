# Air Hockey 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の エアホッケー **Air Hockey** を、かなの 日本語に した 版です。

- 元の ゲーム: **Air Hockey** — 作者 **Brandon Thacker** さん (おんがく・こうかおん: Grayson Solis さん)
  - ソース: https://github.com/BThacker/nes_air_hockey_public
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳と 改造の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- CPU が 止まって ゲームが すすまなく なる バグも 直して あります (下の 「CPU が 止まる バグの 直し」)。
- 遊ぶ: https://8bit-hub.satoru.net/run/airhockey_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573](https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573) (日本語版などを 作る ときに 使った 版、2026-08-28)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/BThacker/nes_air_hockey_public original
    git -C original checkout 42a70d57a3e73a74aa127d424a8f7f91d03be573

元の ROM (md5 `a54d650449a987f389cad8ac4da3c90e`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/airhockey.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `42a70d5`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/airhockey.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `42a70d5` を そのまま)。ライセンスは `original/LICENSE` |
| `original/airhockey.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの、REV1A)。ソースは NESFab 1.8 で `air_hockey_rev1A.nes` を 作る しくみですが、NESFab は ここに ないので、同じ ROM に なるかは 確かめて いません |
| `ja/airhockey_ja.nes` | 日本語版の ROM |
| `ja/airhockey_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `fix/airhockey_fix.py` | CPU が 止まる バグを 直す スクリプト (日本語版も これを 使う) |
| `fix/airhockey.nes` | バグを 直した 英語の ROM |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/airhockey_ja.py ja/airhockey_ja.nes
```

元の ROM (`original/airhockey.nes`、md5 `a54d650449a987f389cad8ac4da3c90e`) の 文字の 部分を 書きかえ、CPU が 止まる バグを 直します。ほかの ゲームの 動きは 変えて いません。

- メニューの 文は 8×8 の タイルの 表なので、同じ 場所に かなの タイル番号を 書く
- スプライトの 文 (はんそく・やめる・もういちど・ゴール!!・リプレイ) は、スプライトの 数を かえずに、タイルと 位置だけ 書きかえる
- 題の 画面の 名前表 (RLZ) を ほどいて 「にほんごばん (ひこうしき)」を 足し、もどす。元の 場所には 入らないので PRG の 空き ($FE00〜) に 置いて、ポインタを 直す
- かなの 字形は、背景と スプライトの 空いて いて 使わない タイルに 置く。英字・数字は 元の ゲームの 字を 使う

ロゴ (AIR HOCKEY)、「© 2025 BLT GAMES」、REV1A は そのままです。
かんたんな 英語 (1 PLAYER・2 PLAYER・SCORE・3/5/7 GOALS・COLOR と 色の 名前・PAUSED・GAME OVER・DEMO) は、そのまま 読めるので 英語の ままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| THEME | コート |
| ARCADE / SPACE / RETRO | アーケード / うちゅう / レトロ |
| SKILL | つよさ |
| EASY / NORMAL / HARD | かんたん / ふつう / むずかしい |
| EXIT GAME | ゲームを やめる |
| REMATCH | もういちど |
| TRAP!! (円ばんを 止めすぎた とき) | はんそく! |
| GOAL!! | ゴール!! |
| REPLAY | リプレイ |
| (足した 文) | にほんごばん (ひこうしき) |

## CPU が 止まる バグの 直し

```
python3 fix/airhockey_fix.py fix/airhockey.nes
```

- バグ: 1 人で 遊ぶ とき (とくに ふつう・むずかしい)、円ばんが CPU 側の 右 半分で 止まると、CPU が 左の かべの 前で 止まった ままに なり、
  ゲームが すすまなく なる。元の ROM でも 同じ ように おきる、作者の ゲームの バグです。
- わけ: CPU が ねらう 場所を 計算する `predict_puck_position()` (`original/src/air_hockey_drone.fab`) で、
  円ばんの x を 符号つきの 8.8 の 数 (SF、-128〜127.99) に して `clamp_sf(x, 79, 177)` に わたして いる。
  x が 128 以上 だと 負の 数に なり (177 も 負に なる)、いつも 79 (左の かべ) が かえって くる。
- 直しかた: その x の clamp を よぶ 2 か所 ($D4C5・$D510 の `jsr $FC53`) を、同じ 引数で 符号なしで くらべる 38 バイトの 小さな 手続き
  ($FF20〜、PRG の 空き) に 向ける。y の 計算や ほかの ところは そのまま。
- 日本語版 (`ja/airhockey_ja.py`) も 同じ 直しを あてます。

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Air Hockey — Japanese version (unofficial)

A Japanese (kana) translation of the NES game **Air Hockey** by **Brandon Thacker**
(https://github.com/BThacker/nes_air_hockey_public, MIT license; music and sound effects by Grayson Solis).
This is an unofficial translation, made with the author's permission to translate and modify (by email, 2026-12-09); it is not affiliated with the author.
It also fixes a bug where the CPU opponent stops and the game cannot continue (see below).

Copyright (c) 2025 Brandon Thacker. See `LICENSE`.

- `original/` (not included here) holds the author's source at the latest commit (`42a70d5`) and the original ROM used on 8BIT-HUB (REV1A).
  The source builds `air_hockey_rev1A.nes` with NESFab 1.8; NESFab is not included, so a byte-for-byte rebuild was not checked.
- `ja/airhockey_ja.py` patches the original ROM into the Japanese one: `python3 ja/airhockey_ja.py ja/airhockey_ja.nes`.
  Menu text tables are rewritten in place with kana tiles (Misaki font, `ja/kana8.json`, in unused tiles);
  sprite messages (EXIT GAME → ゲームを やめる, REMATCH → もういちど, TRAP!! → はんそく!, GOAL!! → ゴール!!, REPLAY → リプレイ) keep the same sprite count; the RLZ title nametable gets
  「にほんごばん (ひこうしき)」 and is moved to free PRG space at $FE00. Apart from the CPU fix, gameplay is unchanged.
  EASY / NORMAL / HARD become かんたん / ふつう / むずかしい; the other menu changes are THEME → コート (ARCADE / SPACE / RETRO → アーケード / うちゅう / レトロ) and SKILL → つよさ.
  The logo, "© 2025 BLT GAMES", REV1A and simple English words (PLAYER, SCORE, GOALS, colors, PAUSED, GAME OVER, DEMO) are kept.
  The script also applies the CPU fix from `fix/`.
- Play it at https://8bit-hub.satoru.net/run/airhockey_ja .
- CPU fix (`fix/airhockey_fix.py`, output `fix/airhockey.nes`, an English ROM with only the fix):
  in one-player games (mostly NORMAL and HARD) the CPU could park at the left wall while the puck rested in the right half of its side, so the game never continued.
  This happens in the original ROM too. `predict_puck_position()` converts the puck x to SF (signed 8.8, −128 to 127.99) and calls `clamp_sf(x, 79, 177)`;
  for x ≥ 128 the value (and the bound 177) wraps negative, so the clamp always returns 79.
  The fix redirects the two `jsr $FC53` calls for that x clamp ($D4C5, $D510) to a 38-byte unsigned clamp with the same arguments at $FF20 (free PRG space).
  Nothing else is changed.
