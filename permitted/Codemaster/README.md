# Codemaster — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **The copyright belongs to the original author, who released this game under the GNU GPL v3.** The original source is on the author's GitHub ([`LICENSE`](LICENSE)). Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first.

A version of the NES code-breaking game **Codemaster** with Japanese kana text added.

- Original game: **Codemaster**, by **Daniel Vukelich**
  - Source: https://github.com/DanielVukelich/Codemaster-NES-homebrew
  - License chosen by the author for the original game: GNU GPL v3 (`LICENSE`). The Japanese version is distributed under this same GPL
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- As the author asked, we follow the GPL. The original source is on the author's GitHub, and everything needed to make the Japanese version is here.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/codemaster_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d](https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d) (the version we used, 2016-12-28)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/DanielVukelich/Codemaster-NES-homebrew original
    git -C original checkout db5405b2860af7f6238dca13f398c505f4a4529d

The original ROM is `Game/ROM/CodeMaster_Main.nes` in that source (md5 `d13ce58d2b18b1fe2040658a80a9d436`).

## Contents

ROM files (`*.nes`) are not kept in this repository. The original ROM comes in `Game/ROM/` of the author's source. Once you have set up [`original/`](original/) as above, you can make the Japanese version as described in "How to build" below.

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `db5405b2860af7f6238dca13f398c505f4a4529d`, 2016-12-28) |
| `original/Game/ROM/CodeMaster_Main.nes` | The original ROM (it comes with the source; the same as the one used on 8BIT-HUB, md5 `d13ce58d2b18b1fe2040658a80a9d436`) |
| `ja/codemaster_ja.nes` | The Japanese ROM (md5 `478266e3d662b31e35f25683ee7ca80d`) |
| [`ja/codemaster_ja.py`](ja/codemaster_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/codemaster_ja.py ja/codemaster_ja.nes
```

Only the text of the original ROM is rewritten. Not one byte of the program is changed.

- Every screen is just a copy of a nametable in the ROM (`original/Game/src/Nametable/*.bin`), so the text inside the nametables is rewritten
- The kana glyphs go into empty tiles with the same numbers ($C8–) in pattern tables 0 and 1 (no screen or sprite uses them)
- The result is byte-for-byte the same every time you build it

To build the ROM from the original source, run `ASM6 CodeMaster_Main.asm ROM/CodeMaster.nes` in `original/Game/` with [ASM6](http://www.romhacking.net/utilities/674/) (as the original README says).
We do not have ASM6 here, so we have not tried a rebuild, but we checked that the source's CHR (`CodeMaster_CHR.CHR`) and its 5 nametables are byte-for-byte the same as in the original ROM.

Kept in the original language: "1PLAYER / 2PLAYER", "GAME OVER", "PRESS START", "A+↑" and similar, which are easy English, as well as the logo (CODE MASTER), "BY DANIEL VUKELICH" and "©2013".

## Translated text

| Original | Japanese |
|---|---|
| SELECT DIFFICULTY | むずかしさを えらんで |
| NORMAL | ふつう |
| HARD | むずかしい |
| PLAYER 2:SET CODE | 2P が あんごうを きめる |
| THE CODE WAS | あんごう は |
| (added line) | にほんごばん (ひこうしき) |

## License

The same as the original game: **GNU GPL v3** ([`LICENSE`](LICENSE)). The script and ROM of this Japanese version are also under the GPL v3.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
