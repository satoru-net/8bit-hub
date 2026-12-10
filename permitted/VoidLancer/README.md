# VOID LANCER 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の たてスクロール シューティング **VOID LANCER** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **VOID LANCER** — 作者 **Riyoway** さん
  - ソース: https://github.com/Riyoway/void-lancer-nes (v1.0.0、コミット `3eb8753`)
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`、https://github.com/Riyoway/void-lancer-nes/blob/main/LICENSE)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、**非公式の 日本語訳** です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b](https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b) (日本語版などを 作る ときに 使った 版、2026-09-06)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/Riyoway/void-lancer-nes original
    git -C original checkout 3eb87532f11d30dba2b7a8e3832a52213ab6b62b

元の ROM (md5 `811d61262ed7bd778f20727360b1ed8e`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/voidlancer.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `3eb8753`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/voidlancer.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の コミット `3eb8753`「Initial release v1.0.0」を そのまま)。ライセンスは `original/LICENSE` |
| `original/voidlancer.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの)。ソースから `python3 tools/build.py` で 作った ROM と 1 バイトも ちがわない |
| `ja/voidlancer_ja.nes` | 日本語版の ROM |
| `ja/voidlancer_ja.py` | 元の ROM から 日本語版を 作る スクリプト (訳した 文も ぜんぶ この 中) |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/voidlancer_ja.py ja/voidlancer_ja.nes
```

元の ROM (`original/voidlancer.nes`、md5 `811d61262ed7bd778f20727360b1ed8e`、NROM、PRG 32K / CHR 8K) の
画面の データ (ネームテーブル) と BG の 絵 (CHR) だけを 書きかえます。プログラムの コードは 1 バイトも 変えません。
何度 作っても 同じ ROM に なります (md5 `175b1e360be16d135371315897518a41`)。

- 文字は 「ASCII コード = タイル番号」。どの 画面も 使って いない タイル (英小文字の 重複・使わない 記号と 数字) 50 まいに かなを 置く
- 書きかえる 画面は 題・ゲームオーバー・クリアの 3 枚。文は 元と 同じ 行の まん中に 置く
- 題の 画面の 行 25 (星だけの 行) に 「にほんごばん (ひこうしき)」を 足す
- クリア画面で 「MISSION COMPLETE」が かぶって いた 左の わくを 1 マス もどす (文が 短く なったので)
- プログラムは 絵を 読まず、画面の データは 画面を 出す ときに PPU へ 送るだけ。JSNES で 同じ 入力を あたえて、
  RAM (毎フレーム) と 音が 元と まったく 同じ こと、ゲーム中の 画面が 同じ ことを たしかめた

英語の まま の もの: ロゴ 「VOID LANCER」、START、1 PLAYER、FINAL SCORE、「// 01」 (かんたんな 英語で 読める ため)。
ゲーム中の スコアや 残りの 数は 数字と 絵 だけなので、変えて いません。

## 訳した 文

| 元 | 日本語 |
|---|---|
| VOID SIGNAL DIVISION | ボイド しんごう ぶたい |
| FIRE / PULSE (A・B ボタン) | ショット / ボム |
| VOID SIGNAL // 01 | ボイド しんごう // 01 |
| (足した 文) | にほんごばん (ひこうしき) |
| LANCER LOST | ランサーを うしなった |
| SIGNAL DEAD | しんごうが とだえた |
| RETRY THE VOID | もう いちど ボイドへ |
| CORE SILENCED | コアは しずまった |
| MISSION COMPLETE | にんむ かんりょう |
| VOID IS QUIET | ボイドは しずかに なった |
| PRESS START (ゲームオーバー・クリア) | スタートを おしてね |

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# VOID LANCER — Japanese version (unofficial)

A Japanese (kana) version of the NES vertical shooter **VOID LANCER** by **Riyoway**
(source https://github.com/Riyoway/void-lancer-nes, MIT license: https://github.com/Riyoway/void-lancer-nes/blob/main/LICENSE).
This is an **unofficial Japanese translation**, made with the author's permission (by email); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at commit `3eb8753` ("Initial release v1.0.0"), plus the original ROM `voidlancer.nes`
  (md5 `811d61262ed7bd778f20727360b1ed8e`). Building that commit with `python3 tools/build.py` gives a byte-identical ROM.
- `ja/voidlancer_ja.py` patches the original ROM into the Japanese one: `python3 ja/voidlancer_ja.py ja/voidlancer_ja.nes`
  (reproducible, md5 `175b1e360be16d135371315897518a41`). Only nametable bytes and background CHR are changed; no code is touched:
  - text tiles are ASCII codes; 50 kana glyphs (Misaki font, `ja/kana8.json`) go into background tiles that no screen uses
    (duplicate lowercase letters, unused punctuation and digits);
  - the title, game-over and mission-complete nametables get the Japanese text (including PRESS START → スタートを おしてね) on the same rows, centred; the title screen
    gains a line 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") on row 25; on the win screen the left frame tile
    that "MISSION COMPLETE" used to cover is restored;
  - the program never reads CHR and only copies nametables to the PPU, so behaviour is unchanged. Checked in JSNES with identical
    inputs (title idle, play to game over, retry, play to the ending): RAM every frame and the audio stream are identical to the
    original, and gameplay frames are pixel-identical.
- Kept in English: the "VOID LANCER" logo, START, 1 PLAYER, FINAL SCORE and "// 01" (simple English that Japanese
  players read as is).
