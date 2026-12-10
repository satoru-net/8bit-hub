# 2048 — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **2048** by **mmuszkow** (Maciek)
(https://github.com/mmuszkow/2048-nes, Unlicense / public domain, see `LICENSE`). It also adds sliding tiles and a few other things (below).
This is an unofficial version, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
Like the original, this version is released under the Unlicense. The kana glyphs are from the Misaki font by Num Kadoma.

- `ja/2048_ja.py` builds the ROMs from the original source; the translated text and the added C code are inside it. `original/` is not modified.
- `ja/2048_ja.nes` is the Japanese ROM: the title screen and the messages at the end are in kana.
- `ja/2048_mod.nes` is an English ROM with the same additions, made for the author to check.

Build (needs [cc65](https://github.com/cc65/cc65)):

```
CC65=/path/to/cc65 python3 ja/2048_ja.py ja/2048_ja.nes
CC65=/path/to/cc65 MOD_LANG=en python3 ja/2048_ja.py ja/2048_mod.nes   # English mod
```

## What is different from the original

- Tiles slide one cell at a time, with a white arrow in front of each moving tile. Merging tiles overlap by half, shine white, and the number goes up while they shine. New tiles slide in from outside the board.
- The game is cleared as soon as a 2048 tile exists. In the original, `check_state()` returns `NO_CHANGE` while there are empty cells, before it looks for the 2048 tile, so the win only came when the board was full.
- A move counter ("MOVES") above the board.
- Modes on the title screen (D-pad): HARD (default) = make a 2048 tile. EASY = a line reading 2, empty, 4, 8 ("2048") also clears; with 3 of those in place, "REACH" appears and their frames blink.
- Sound effects through FamiTone2's own SFX code (`FT_SFX_ENABLE`, 2 streams): a sound per direction and a chime on merges.
- The cleared tile (and in EASY the line) blinks with its frame until START.
- The ROM is 32K (NROM-256) because of the added code. The game rules in `move()` are unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/2048_ja, https://8bit-hub.satoru.net/run/2048_mod

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd](https://github.com/mmuszkow/2048-nes/tree/d0b2841384b7881619e53863d5bb7a27263ccccd) (the version we used, 2019-02-21)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mmuszkow/2048-nes original
    git -C original checkout d0b2841384b7881619e53863d5bb7a27263ccccd

The original ROM is `2048.nes` in that source (md5 `641551f079494b522c1310d7947133d9`).
