# Codemaster 日本語版 (非公式)

> **著作権は 元の 作者に あります。作者は この ゲームを GNU GPL v3 で 公開して います。** GPL の 条件を 守れば、だれでも 使い、改造し、配る ことが できます (条件は `LICENSE`)。8BIT-HUB は、これに 条件を 足しません。GPL の 決まりに したがい、ソースを ここに 置いて います。
>
> **The copyright belongs to the original author, who released this game under the GNU GPL v3.** Anyone may use, modify and redistribute it under the terms of that license (`LICENSE`). 8BIT-HUB adds no further conditions. As the GPL requires, the source is kept here.

NES の あんごう あて ゲーム **Codemaster** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Codemaster** — 作者 **Daniel Vukelich** さん
  - ソース: https://github.com/DanielVukelich/Codemaster-NES-homebrew
  - 作者が 元の ゲームに つけた ライセンス: GNU GPL v3 (`LICENSE`)。日本語版も、作者が 決めた この GPL に したがって 配ります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 作者の 希望で GPL に したがいます。元の ソース ぜんぶと、日本語版を 作る ための もの ぜんぶを ここに 置いて います。
- 遊ぶ: https://8bit-hub.satoru.net/run/codemaster_ja (8BIT-HUB)

## 中身

ROM の ファイル (`*.nes`) は この リポジトリに 入れて いません。元の ROM は 作者の GitHub の https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d/Game/ROM に あります。`original/Game/ROM/` に 置くと、下の「作り方」で 日本語版を 作れます。
ROM files (`*.nes`) are not kept in this repository. Get the original ROM from the author's GitHub (link above) and put it in `original/Game/ROM/`; the script then builds the Japanese ROM.

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `db5405b2860af7f6238dca13f398c505f4a4529d`、2016-12-28 を そのまま。`.git` は のぞいた) |
| `original/Game/ROM/CodeMaster_Main.nes` | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ、md5 `d13ce58d2b18b1fe2040658a80a9d436`) |
| `ja/codemaster_ja.nes` | 日本語版の ROM (md5 `478266e3d662b31e35f25683ee7ca80d`) |
| `ja/codemaster_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/codemaster_ja.py ja/codemaster_ja.nes
```

元の ROM の 文字の 部分だけを 書きかえます。プログラムは 1 バイトも 変えて いません。

- 画面は ぜんぶ ROM の 中の 名前表 (`original/Game/src/Nametable/*.bin`) を 写す だけ なので、名前表の 中の 文字を 書きかえる
- かなの 字形は、パターン表 0 と 1 の 同じ 番号 ($C8〜) の 空いた タイルに 置く (どの 画面にも スプライトにも 使って いない)
- 何回 作っても 同じ バイトに なります

元の ソースから ROM を 作るには、[ASM6](http://www.romhacking.net/utilities/674/) で `original/Game/` の 中で
`ASM6 CodeMaster_Main.asm ROM/CodeMaster.nes` と します (元の README の とおり)。
ここでは ASM6 が ないので 作りなおしは 試して いませんが、ソースの CHR (`CodeMaster_CHR.CHR`) と 5 つの 名前表は、元の ROM の 中身と 1 バイトも ちがわない ことを 確かめました。

「1PLAYER / 2PLAYER」「GAME OVER」「PRESS START」「A+↑」などは やさしい 英語 なので そのままです。
ロゴ (CODE MASTER)・「BY DANIEL VUKELICH」・「©2013」も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| SELECT DIFFICULTY | むずかしさを えらんで |
| NORMAL | ふつう |
| HARD | むずかしい |
| PLAYER 2:SET CODE | 2P が あんごうを きめる |
| THE CODE WAS | あんごう は |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **GNU GPL v3** です (`LICENSE`)。この 日本語版の スクリプトと ROM も GPL v3 です。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Codemaster — Japanese version (unofficial)

A Japanese (kana) version of the NES code-breaking game **Codemaster** by **Daniel Vukelich**
(https://github.com/DanielVukelich/Codemaster-NES-homebrew, GNU GPL v3).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
As the author asked, it follows the GPL: this folder holds the complete upstream source and everything needed to build the Japanese ROM.

- `original/` is the upstream source at commit `db5405b2860af7f6238dca13f398c505f4a4529d` (2016-12-28, the latest), without `.git`.
  Its prebuilt ROM `Game/ROM/CodeMaster_Main.nes` is byte-identical to the one used on 8BIT-HUB (md5 `d13ce58d2b18b1fe2040658a80a9d436`).
- The modified form is `original/` + `ja/codemaster_ja.py` + `ja/kana8.json`. Build: `python3 ja/codemaster_ja.py ja/codemaster_ja.nes`
  (reproducible; output md5 `478266e3d662b31e35f25683ee7ca80d`).
- Every screen is a nametable copied from ROM, so the script only rewrites text tiles inside those nametables and draws kana
  (Misaki font) into tiles $C8– that are blank in both pattern tables and unused by any screen or sprite. No code bytes change.
- Rebuilding the upstream ROM needs ASM6 (`ASM6 CodeMaster_Main.asm ROM/CodeMaster.nes` in `Game/`). It was not available here,
  so a full rebuild was not tested; the CHR file and all five nametables were checked to match the shipped ROM byte for byte.
- "1PLAYER / 2PLAYER", "GAME OVER", "PRESS START" and the button labels stay in English (easy words), as do the logo, the credit and "©2013".
- Play it at https://8bit-hub.satoru.net/run/codemaster_ja .
