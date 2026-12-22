# Annalog — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **The copyright belongs to the original author, who released this game under the GNU GPL v3 or later.** The original source is on the author's GitHub ([`LICENSE`](LICENSE)). Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first.

A version of the NES action puzzle game **Annalog** with its dialog and menus in Japanese kana.
It also adds a **settings menu, 「せってい」**, to the title menu, which the original game does not have. The language of "menus and dialog" and of "machine instructions" can each be set to Japanese or English.
It also adds optional **"Easy" machine rules** (きかいの きまり: やさしい), a mod of the game rules made with the author's OK. They are on by default (choose ふつう for the original rules).

- Original game: **Annalog**, by **Matthew D. Steele**
  - Source: https://github.com/mdsteele/annalog
  - License chosen by the author for the original game: GNU GPL v3 or later (`LICENSE`). The Japanese version is distributed under this same GPL
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- This Japanese version is also under the **GPL v3 or later**. All of the modified source is in this folder.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/annalog_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79](https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79) (the version we used)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mdsteele/annalog original
    git -C original checkout d267768ec4e84bcd5d08e20168d6c0d8684c8c79

The original ROM (md5 `d84005749c8c64650bdb21df8e7956ae`) is not in that source. Run `make GIT_REV=v1.0.0` in `original/` and copy `out/annalog.nes` to `original/annalog.nes`.

## Contents

ROM files (`*.nes`) are not kept in this repository. The Japanese ROM can be built from source as described in "How to build" below ([`ja/source/`](ja/source/) is enough on its own).

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (GitHub commit `d267768`, one commit after v1.0.0; only the Makefile differs) |
| `original/annalog.nes` (not here) | The original ROM (v1.0.0, the one used on 8BIT-HUB, md5 `d84005749c8c64650bdb21df8e7956ae`) |
| [`ja/source/`](ja/source/) | The complete source of the Japanese version ([`original/`](original/) plus the Japanese changes) |
| [`ja/annalog-ja.patch`](ja/annalog-ja.patch) | The difference between [`original/`](original/) and [`ja/source/`](ja/source/) (`diff -ruN`) |
| [`ja/annalog_ja.py`](ja/annalog_ja.py) | The build script |
| `ja/annalog_ja.nes` | The Japanese ROM (md5 `4f7766772d092bba3e3bf3fd055d8db9`) |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8), from Misaki Gothic 2nd by Num Kadoma. The same as [`ja/source/build/misaki8.json`](ja/source/build/misaki8.json) |

## How to build

You need cc65 (ca65 / ld65; checked with V2.19), make, gcc and python3.

```
python3 ja/annalog_ja.py ja/annalog_ja.nes
```

1. It builds [`original/`](original/) with `GIT_REV=v1.0.0` and checks that the result is byte-for-byte the same as the original ROM.
2. It builds [`ja/source/`](ja/source/) to make the Japanese ROM (and checks that the md5 is `4f776677…`).
3. With [`build/ja_check.py`](ja/source/build/ja_check.py), it checks that the 495 messages in the ROM match the translation.

Both are built in a temporary folder, so this folder stays clean. If cc65 is not in your PATH, set `CC65_BIN=/path/to/cc65/bin`.
Running `make` directly in `ja/source/` gives the same ROM (the revision text is fixed to `JA-EA54B28`, so git is not needed).
To make the kana tiles (`.ahi`) again, run `python3 build/ja_setup.py` in `ja/source/` (git is not needed; the original tiles are in [`ja/orig-tiles/`](ja/source/ja/orig-tiles/)).

## What was changed

The gameplay is unchanged. Only the text, and the way text is shown, were changed.

- The dialog, signs and papers (495 messages) are translated into kana ([`ja/source/ja/text0.txt`](ja/source/ja/text0.txt), [`ja/source/ja/text1.txt`](ja/source/ja/text1.txt), [`ja/source/ja/text2.txt`](ja/source/ja/text2.txt); the wording rules are in [`ja/GLOSSARY.md`](ja/source/ja/GLOSSARY.md))
- Kana tiles: only inside the dialog window, CHR08 ($80–$BF) is switched to a kana bank by the window IRQ, and restored in NMI ([`src/window.asm`](ja/source/src/window.asm), [`src/nmi.asm`](ja/source/src/nmi.asm), [`src/mmc3.inc`](ja/source/src/mmc3.inc)). The lowercase letter tiles ($20–$39) and 2 spare terrain tiles ($1E, $1F) are also used for katakana, so English on the screen is in capital letters
- Text compression: $C0–$FC and $01–$1D are used as two-character pairs ([`build/text2asm.py`](ja/source/build/text2asm.py), [`src/text.asm`](ja/source/src/text.asm))
- Also translated: the title menu, the delete confirmation, the prologue (in both English and Japanese), the area names and labels on the pause screen, the names of the program instructions, and the erase / debug menus
- Changed files are marked `(Japanese version)`. All the differences are in [`ja/annalog-ja.patch`](ja/annalog-ja.patch)

## Settings (2026-12-12)

You can choose the language in 「せってい」 (Settings) on the title menu. The choice is kept in the save area ([`src/settings.asm`](ja/source/src/settings.asm), [`src/lang.inc`](ja/source/src/lang.inc)).

| メニューや かいわ (menus and dialog) | きかいの めいれい (machine instructions) | Result |
|---|---|---|
| にほんご (Japanese) | にほんご (Japanese) | Everything in Japanese (the default) |
| にほんご (Japanese) | えいご (English) | Only the instruction names are in the original English (COPY, GOTO, IF …) |
| えいご (English) | にほんご (Japanese) | English, with only the instruction names in Japanese |
| えいご (English) | えいご (English) | Everything in the original English |

- The ROM grew from 384KB to 768KB (512KB PRG, 256KB CHR). It holds the text in 4 forms (Ja / En / Jx / Ej in [`build/text2asm.py`](ja/source/build/text2asm.py)).
- The text that is swapped in when the instructions are set to English is in [`ja/source/ja/text2_code.txt`](ja/source/ja/text2_code.txt); for the opposite case (English with Japanese instructions) it is in [`ja/source/ja/text2_en_code.txt`](ja/source/ja/text2_en_code.txt).
- The original English pictures and letter graphics are at the Japanese graphics' bank number + $80.

## Easy machine rules (2026-12-16, a mod)

「せってい」 also has **きかいの きまり (machine rules): ふつう (Normal) / やさしい (Easy)**. Easy is the default (since 2026-12-16); Normal plays exactly like the original. Easy is a modification made by this site; the author, Matthew D. Steele, said it is fine to share it as long as people know it is a modded version.

With Easy rules ([`src/machine.asm`](ja/source/src/machine.asm)):

- A MOVE or ACT that a machine cannot do is skipped instead of stopping the machine with an error.
- An IF applies to every instruction up to the next IF (or the end of the program). IFs in a row work as "and".
- A new instruction, **もどる (RET)**: the machine goes back to its starting position and then goes on to the next instruction. If it is already there (nothing has run since it started or came back), it just goes on. Put it on the first line to start every loop from the same place. Levers, damaged walls and bosses are not reset. It is stored as a NOP with a nonzero low nibble ($f1) and appears in the instruction menu only under Easy rules.
- A MOVE directly followed by a TIL checks the TIL condition first and skips both if it is already true. A TIL gives up after 10 tries in a row and goes on to the next instruction.

## Translated text (main lines)

| Original | Japanese |
|---|---|
| CONTINUE / NEW GAME / CREDITS | つづきから / はじめから / スタッフ |
| CANCEL / DELETE | やめる / けす |
| DELETE EXISTING SAVE DATA? | セーブを けしますか? |
| Well... / Maybe this time / will be different. | さて... / こんどこそ / ちがう かも しれない. (the English is kept too) |
| Can't sleep, Anna? | ねむれないの, アンナ? |
| Your brother Alex is up late, too. | おにいちゃんの アレックスも まだ おきて いるわ. |
| Current area: Bartik Town | ばしょ: バルチクの まち |
| Time: | じかん: |
| COPY / SYNC / GOTO / IF / MOVE / END | うつす / あわせる / とぶ / もし / うごく / おわり |
| (and the rest of the 495 dialog, sign and paper messages) | [`ja/source/ja/text0.txt`](ja/source/ja/text0.txt), [`ja/source/ja/text1.txt`](ja/source/ja/text1.txt), [`ja/source/ja/text2.txt`](ja/source/ja/text2.txt) |

## Kept in English

- The ANNALOG logo, the staff roll, and the author's name and URL (only changed to capital letters)
- The numbers at the ending (COMPLETION / DEATHS / TIME), the bosses' names and descriptions, and "SEVEN YEARS LATER..."
- The deliberately garbled English on the broken screens (lowercase changed to capitals)
- Register names (A, B, X, Y …)

The title screen does not show 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)").

## Screenshots and the comparison table

The screenshots (`ja/shots/`) and the comparison table of all the text (`ja/compare.html`) show scenes from late in the game, so they are not public, to avoid spoilers. `ja/shots.mjs` (takes the screenshots) and `ja/compare.py` (makes the table) are here, so you can make them yourself.

## License

The same as the original game: **GNU GPL v3 or later** ([`LICENSE`](LICENSE)). The Japanese changes and the scripts are under the same license.
Modified in December 2026 for the Japanese version (the changes are listed above and in [`ja/annalog-ja.patch`](ja/annalog-ja.patch)).
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
