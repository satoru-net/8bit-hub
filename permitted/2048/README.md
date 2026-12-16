# 2048 — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES game **2048** with Japanese kana text and animation of the tiles sliding.

- Original game: **2048**, by **mmuszkow** (Maciek)
  - Source: https://github.com/mmuszkow/2048-nes (commit `d0b2841`, 2019-02-21)
  - License chosen by the author for the original game: Unlicense (public domain) (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial version and is not affiliated with the original author.
- This version is also released under the Unlicense (public domain).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/2048_ja (Japanese), https://8bit-hub.satoru.net/run/2048_mod (English mod)

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd](https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd) (the version we used, 2019-02-21)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mmuszkow/2048-nes original
    git -C original checkout d0b2841384b7881619e53863d5bb7a27263ccccd

The original ROM is `2048.nes` in that source (md5 `641551f079494b522c1310d7947133d9`).

## Differences from the original

- The title screen and the messages at the end (shown vertically at the right edge) are in kana.
- When you press a direction, the tiles slide one cell at a time (in the original they change all at once). A white arrow (a sprite) pointing in the direction of travel appears in front of each moving tile.
- Tiles with the same number overlap by half and shine white, and the number goes up while they shine.
- A new tile (NEW) slides in from outside the board, from the side that the tiles moved away from. The NEW mark from the last turn disappears when the next move starts.
- When a line (left to right, or top to bottom) reads "2, empty, 4, 8", it can be read as 2048. When the three tiles 2, 4 and 8 are in place (and the second cell is still filled), it is "REACH": the frames around those 3 tiles blink yellow and white (the top and bottom of the second tile's frame do not), and 「リーチ」 appears outside the board. When the second cell becomes empty the line is complete: it shines and a short tune plays (the music stops for a moment). This is in EASY only, and it clears the game. What cleared the game (the 2048 tile, or in EASY also the line) blinks white until you press START, and its frame blinks yellow and white. Where tiles move and what merges is still decided by the original `move()` (the rules are the same).
- Modes: chosen with the D-pad on the title screen (sprites; HARD is the default). Below it says 「2048 そろえば」 ("if 2048 lines up") or 「2048 できるまで」 ("until you make 2048"). (The "20" is background digits and the rest is sprites, because there is no room for more background kana.) 「スタートで はじめる」 and 「セレクトで…」 were moved down by 2 and 3 rows. EASY is also cleared when a line reads "2048". HARD goes on until you make a 2048 tile (and shows neither REACH nor the "2048" line). The mode is shown at the top right of the board.
- The number of moves is counted and shown above the board as 「てすう」 (sprites; "MOVES" in the English mod).
- Sound effects: on moving (a different sound for up, down, left and right) and on merging (the bigger the number, the higher the sound). They use FamiTone2's own sound effect feature, turned on (`FT_SFX_ENABLE`, 2 streams). The hidden NEW sprite is placed off the screen (y 240) instead of at the top left (0,0) as in the original.
- In the original, the game was not cleared until the whole board was full, even after making 2048 (`check_state()` looks for empty cells first and returns `NO_CHANGE`). This is fixed so that the game is cleared as soon as 2048 is made.
- The added code does not fit in 16K, so the ROM is 32K (NROM-256).

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (GitHub commit `d0b2841`, unmodified). `original/2048.nes` is the original ROM |
| `ja/2048_ja.nes` | The Japanese ROM |
| [`ja/2048_ja.py`](ja/2048_ja.py) | Script that makes the Japanese version from the original source (the translated text and the added C code are also in it) |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8) |
| `ja/2048_mod.nes` | ROM of the English mod (the same added features with English text, for the author to check) |

## How to build

You need cc65 (https://github.com/cc65/cc65).

```
CC65=/path/to/cc65 python3 ja/2048_ja.py ja/2048_ja.nes
CC65=/path/to/cc65 MOD_LANG=en python3 ja/2048_ja.py ja/2048_mod.nes   # English mod
```

It copies [`original/`](original/) to a temporary folder, rewrites `2048.c` (text, palette, added features), `2048.chr`, `2048.cfg` and `crt0.s`, and builds with cc65. `original/` is not changed.

## Bug-fix build of the original (fix/)

A build of the author's original game with only bugs fixed (2026-12-16), made for the author to check. The look and the rules are the same as the original.
Play: https://8bit-hub.satoru.net/run/2048_fix (not in the game list)

- `fix/fix2048.py` makes the fixed `2048.c` from the original source; `fix/2048-fixes.patch` is the same change as a diff; `fix/2048_fix.nes` is the ROM (16K, NROM-128, like the original).
- Fixed: the second merge in `move(PAD_DOWN)` (wrong cells), two merges in one line ([2,2,2,2] -> [4,4,0,0]), the notification counter now goes down at most once per frame, unused sprites are placed off screen (y=240), `prev_map` is reset on restart (the whole board is redrawn), and `check_state()` looks for 2048 before empty cells.
- Build: `python3 fix/fix2048.py original/2048.c 2048.c`, then build `2048.c` with cc65 as in the original `make.sh`.

## License

The original game is under the **Unlicense (public domain)** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
