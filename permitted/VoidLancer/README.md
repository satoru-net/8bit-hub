# VOID LANCER — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES vertical scrolling shooter **VOID LANCER** with Japanese kana text added.

- Original game: **VOID LANCER**, by **Riyoway**
  - Source: https://github.com/Riyoway/void-lancer-nes (v1.0.0, commit `3eb8753`)
  - License chosen by the author for the original game: MIT License (`LICENSE`, https://github.com/Riyoway/void-lancer-nes/blob/main/LICENSE). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/voidlancer_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b](https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b) (the version we used, 2026-09-06)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/Riyoway/void-lancer-nes original
    git -C original checkout 3eb87532f11d30dba2b7a8e3832a52213ab6b62b

The original ROM (md5 `811d61262ed7bd778f20727360b1ed8e`) is not in that source. Save the one from the author's page or release as `original/voidlancer.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (GitHub commit `3eb8753`, "Initial release v1.0.0", unmodified). Its license is `original/LICENSE` |
| `original/voidlancer.nes` (not here) | The original ROM (the one used on 8BIT-HUB). It is byte-for-byte the same as the ROM built from the source with `python3 tools/build.py` |
| `ja/voidlancer_ja.nes` | The Japanese ROM |
| [`ja/voidlancer_ja.py`](ja/voidlancer_ja.py) | Script that makes the Japanese version from the original ROM (all the translated text is in it) |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/voidlancer_ja.py ja/voidlancer_ja.nes
```

Only the screen data (nametables) and the background graphics (CHR) of the original ROM (`original/voidlancer.nes`, md5 `811d61262ed7bd778f20727360b1ed8e`, NROM, 32K PRG / 8K CHR) are rewritten. Not one byte of program code is changed.
The result is the same every time you build it (md5 `175b1e360be16d135371315897518a41`).

- For text, the tile number is the ASCII code. Kana go into 50 tiles that no screen uses (duplicate lowercase letters, unused symbols and digits)
- 3 screens are rewritten: title, game over and clear. The text is centred on the same rows as the original
- 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added on row 25 of the title screen (a row with only stars)
- On the clear screen, one tile of the left frame that "MISSION COMPLETE" used to cover is restored (because the text is shorter)
- The program never reads the graphics, and it only sends the screen data to the PPU when a screen is shown. With the same input in JSNES, we checked that RAM (every frame) and sound are exactly the same as the original, and that the screens during play are the same

Kept in the original language: the logo "VOID LANCER", START, 1 PLAYER, FINAL SCORE and "// 01" (easy English that can be read as it is). The score and the number of lives during play are only digits and pictures, so they are unchanged.

## Translated text

| Original | Japanese |
|---|---|
| VOID SIGNAL DIVISION | ボイド しんごう ぶたい |
| FIRE / PULSE (A and B buttons) | ショット / ボム |
| VOID SIGNAL // 01 | ボイド しんごう // 01 |
| (added line) | にほんごばん (ひこうしき) |
| LANCER LOST | ランサーを うしなった |
| SIGNAL DEAD | しんごうが とだえた |
| RETRY THE VOID | もう いちど ボイドへ |
| CORE SILENCED | コアは しずまった |
| MISSION COMPLETE | にんむ かんりょう |
| VOID IS QUIET | ボイドは しずかに なった |
| PRESS START (game over and clear) | スタートを おしてね |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
