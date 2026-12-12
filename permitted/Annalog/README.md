# Annalog 日本語版 (非公式)

> **著作権は 元の 作者に あります。作者は この ゲームを GNU GPL v3 (またはそれ以降) で 公開して います。** 元の ソースは 作者の GitHub に あります (`LICENSE`)。
>
> **The copyright belongs to the original author, who released this game under the GNU GPL v3 or later.** The original source is on the author's GitHub (`LICENSE`).

NES の アクション パズル **Annalog** の 会話や メニューを、かなの 日本語に した 版です。
題の メニューに、元の ゲームには ない **設定メニュー「せってい」** を 足しました。「メニューや かいわ」と「きかいの めいれい」の 言葉を、べつべつに 日本語か 英語に できます。

- 元の ゲーム: **Annalog** — 作者 **Matthew D. Steele** さん
  - ソース: https://github.com/mdsteele/annalog
  - 作者が 元の ゲームに つけた ライセンス: GNU GPL v3 (またはそれ以降) (`LICENSE`)。日本語版も、作者が 決めた この GPL に したがって 配ります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- この 日本語版も **GPL v3 (またはそれ以降)** です。直した ソースは 全部 この フォルダに 入って います。
- 遊ぶ: https://8bit-hub.satoru.net/run/annalog_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79](https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79) (使った 版。v1.0.0 の 1 つ あと。ちがいは Makefile だけ)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/mdsteele/annalog original
    git -C original checkout d267768ec4e84bcd5d08e20168d6c0d8684c8c79

元の ROM (md5 `d84005749c8c64650bdb21df8e7956ae`) は 上の ソースには 入って いません。`original/` で `make GIT_REV=v1.0.0` すると 同じ ものが `out/annalog.nes` に できるので、`original/annalog.nes` に 写します。

The author's original source is **not included here**. See the author's GitHub (link above, commit `d267768`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/annalog.nes`.

## 中身

ROM の ファイル (`*.nes`) は この リポジトリに 入れて いません。日本語版の ROM は、下の「作り方」で ソースから 作れます (`ja/source/` だけでも 作れます)。
ROM files (`*.nes`) are not kept in this repository. The Japanese ROM can be built from the source here (`ja/source/` is complete on its own).

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の コミット `d267768`、v1.0.0 の 1 つ あと。ちがいは Makefile だけ) |
| `original/annalog.nes` (ここには ありません) | 元の ROM (v1.0.0。8BIT-HUB で 使って いる もの。md5 `d84005749c8c64650bdb21df8e7956ae`) |
| `ja/source/` | 日本語版の ソース 全部 (`original/` に 日本語の 変更を 足した もの) |
| `ja/annalog-ja.patch` | `original/` と `ja/source/` の ちがい (`diff -ruN`) |
| `ja/annalog_ja.py` | 組み立てる スクリプト |
| `ja/annalog_ja.nes` | 日本語版の ROM (md5 `246c7f8d7eeabc7892d2527cfac36054`) |
| `ja/kana8.json` | かなの 字形 (8×8)。美咲ゴシック第2 (門真なむ氏)。`ja/source/build/misaki8.json` と 同じ |

## 作り方

いる もの: cc65 (ca65 / ld65。V2.19 で 確かめた)、make、gcc、python3。

```
python3 ja/annalog_ja.py ja/annalog_ja.nes
```

1. `original/` を `GIT_REV=v1.0.0` で 組み立て、元の ROM と 1 バイトも ちがわない ことを 確かめます。
2. `ja/source/` を 組み立てて、日本語版の ROM を 作ります (md5 `246c7f8d…` に なる ことを 確かめます)。
3. `build/ja_check.py` で、ROM の 中の 495 の 文が 訳と 合うか 調べます。

どちらも 一時 フォルダで 組み立てるので、この フォルダは よごれません。cc65 が PATH に ない ときは `CC65_BIN=/path/to/cc65/bin` を つけます。
`ja/source/` の 中で じかに `make` しても 同じ ROM に なります (版の 文字は `JA-EA54B28` に 固定)。
かなの タイル (`.ahi`) を 作りなおす ときは `ja/source/` で `python3 build/ja_setup.py` (git は いりません。元の タイルは `ja/orig-tiles/`)。

## 何を 変えたか

ゲームの 動きは 変えて いません。変えたのは 文字と、文字を 出す しくみ です。

- 会話・かんばん・メモ (495 個) を かなに 訳した (`ja/source/ja/text0〜2.txt`。言葉の きまりは `ja/GLOSSARY.md`)
- かなの タイル: 会話の わくの 中 だけ、CHR08 ($80〜$BF) を かなの バンクに 切りかえる (`src/window.asm`、`src/nmi.asm`、`src/mmc3.inc`)。
  英小文字の タイル ($20〜$39) と 地形の 空き 2 まい ($1E・$1F) も カタカナに 使う。そのため 画面に 出る 英語は 大文字に した
- 文の 圧縮: $C0〜$FC と $01〜$1D を 2 文字の 組に 使う (`build/text2asm.py`、`src/text.asm`)
- 題の メニュー、けす 確認、プロローグ (英語と 日本語の 両方)、ポーズ 画面の 地名と 文字、プログラムの 命令の 名前、けす / デバッグ メニュー
- 変えた ファイルには `(Japanese version)` の しるしを つけた。全部の ちがいは `ja/annalog-ja.patch` に あります

## せってい (2026-12-12)

題の メニューの「せってい」で、言葉を えらべます。えらんだ ものは セーブの 場所に のこります (`src/settings.asm`、`src/lang.inc`)。

| メニューや かいわ | きかいの めいれい | どうなるか |
|---|---|---|
| にほんご | にほんご | ぜんぶ 日本語 (はじめは これ) |
| にほんご | えいご | 命令の 名前だけ 元の 英語 (COPY, GOTO, IF …) |
| えいご | にほんご | 英語で、命令の 名前だけ 日本語 |
| えいご | えいご | ぜんぶ 元の 英語 |

- ROM を 384KB から 768KB に 大きく した (PRG 512KB、CHR 256KB)。文は 4 とおり 入って いる (`build/text2asm.py` の Ja / En / Jx / Ej)。
- 「きかいの めいれい: えいご」の ときに 入れかわる 文は、日本語が `ja/source/ja/text2_code.txt`、その 逆 (英語 + 日本語の 命令) が `ja/source/ja/text2_en_code.txt`。
- 元の 英語の 図や 字の 絵は、日本語の 絵の バンクの 番号 + $80 に ある。

## 訳した 文 (おもな もの)

| 元 | 日本語 |
|---|---|
| CONTINUE / NEW GAME / CREDITS | つづきから / はじめから / スタッフ |
| CANCEL / DELETE | やめる / けす |
| DELETE EXISTING SAVE DATA? | セーブを けしますか? |
| Well... / Maybe this time / will be different. | さて... / こんどこそ / ちがう かも しれない. (英語も のこす) |
| Can't sleep, Anna? | ねむれないの, アンナ? |
| Your brother Alex is up late, too. | おにいちゃんの アレックスも まだ おきて いるわ. |
| Current area: Bartik Town | ばしょ: バルチクの まち |
| Time: | じかん: |
| COPY / SYNC / GOTO / IF / MOVE / END | うつす / あわせる / とぶ / もし / うごく / おわり |
| (ほか 会話・かんばん・メモ 495 個) | `ja/source/ja/text0〜2.txt` |

## 英語の まま の もの

- ANNALOG の ロゴ、スタッフ ロール、作者の 名前と URL (大文字に した だけ)
- エンディングの 数字 (COMPLETION / DEATHS / TIME)、ボスの 名前と 説明、「SEVEN YEARS LATER...」
- こわれた 画面の わざと くずれた 英語 (小文字は 大文字に した)
- レジスタの 名前 (A, B, X, Y …)

題の 画面に 「にほんごばん (ひこうしき)」の 文字は ありません。

## ライセンス

元の ゲームと 同じ **GNU GPL v3 (またはそれ以降)** です (`LICENSE`)。日本語の 変更と スクリプトも 同じ ライセンスです。
2026-12 に 日本語版の ために 変えました (変えた ところは 上の 一覧と `ja/annalog-ja.patch`)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Annalog — Japanese version (unofficial)

A Japanese (kana) version of the NES action-puzzle game **Annalog** by **Matthew D. Steele**
(https://github.com/mdsteele/annalog, GNU GPL v3 or later).
It also adds a **settings menu** (せってい) to the title screen, which the original game does not have: menus/dialog and machine instruction names can each be set to Japanese or English.
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
This Japanese version is also licensed under the **GPL v3 or later**, and the complete modified source is in this folder.

- `original/` (only a link to the author's pages here): the author's source at commit `d267768` (one commit after v1.0.0; only the Makefile differs), plus the original ROM
  `original/annalog.nes` (v1.0.0, md5 `d84005749c8c64650bdb21df8e7956ae`, the one used on 8BIT-HUB).
- `ja/source/`: the complete modified source of the Japanese version. `ja/annalog-ja.patch` is the full diff against `original/`.
- `ja/annalog_ja.nes`: the Japanese ROM, md5 `246c7f8d7eeabc7892d2527cfac36054`.
- Build (needs cc65 V2.19, make, gcc, python3): `python3 ja/annalog_ja.py ja/annalog_ja.nes`.
  It builds `original/` with `GIT_REV=v1.0.0` and checks that it matches the original ROM byte for byte, then builds `ja/source/`,
  checks the md5 above, and runs `build/ja_check.py` (all 495 messages in the ROM match the translation). Builds run in a temporary directory.
  Running `make` directly in `ja/source/` gives the same ROM (the revision string is fixed to `JA-EA54B28`, so git is not needed).
- What changed: all 495 dialog/sign/paper texts translated to kana; inside the dialog window the CHR08 bank ($80–$BF) is switched to a kana bank
  by the window IRQ and restored in NMI; the lowercase font tiles ($20–$39) and two spare terrain tiles ($1E, $1F) hold katakana, so on-screen
  English is uppercase; the text compressor uses $C0–$FC and $01–$1D as pair codes. Title menu, erase confirmation, prologue (English kept
  with Japanese below), pause screen labels and area names, console instruction names and the erase/debug menus are translated.
  Modified places are marked `(Japanese version)`. Game logic is unchanged.
- Settings (2026-12-12): the title menu has a settings screen (せってい) that switches menus and dialog
  (メニューや かいわ), and the machine instruction names (きかいの めいれい), between Japanese (にほんご) and the original English (えいご). The choice is kept in SRAM. The ROM is now 512K PRG + 256K CHR and
  holds the text three times (Japanese, English, and Japanese with the original instruction names); see `src/settings.asm` and `build/text2asm.py`.
- Kept in English: the logo, credits and names, ending stats, boss names, "SEVEN YEARS LATER...", the deliberately corrupted console text, register names.
- Play it at https://8bit-hub.satoru.net/run/annalog_ja .
