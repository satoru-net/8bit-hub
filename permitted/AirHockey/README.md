# Air Hockey — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

The NES air hockey game **Air Hockey**, translated into Japanese kana.

- Original game: **Air Hockey**, by **Brandon Thacker** (music and sound effects: Grayson Solis)
  - Source: https://github.com/BThacker/nes_air_hockey_public
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate and modify the game from the author (by email, 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- It also fixes a bug where the CPU player stops and the game cannot continue (see "Fix for the CPU stopping" below).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/airhockey_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573](https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573) (the version we used, 2026-08-28)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/BThacker/nes_air_hockey_public original
    git -C original checkout 42a70d57a3e73a74aa127d424a8f7f91d03be573

The original ROM (md5 `a54d650449a987f389cad8ac4da3c90e`) is not in that source. Save the one from the author's page or release as `original/airhockey.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `42a70d5`, unmodified). Its license is `original/LICENSE` |
| `original/airhockey.nes` (not here) | The original ROM (the one used on 8BIT-HUB, REV1A). The source builds `air_hockey_rev1A.nes` with NESFab 1.8, but we do not have NESFab here, so we have not checked that it gives the same ROM |
| `ja/airhockey_ja.nes` | The Japanese ROM |
| [`ja/airhockey_ja.py`](ja/airhockey_ja.py) | Script that makes the Japanese version from the original ROM |
| [`fix/airhockey_fix.py`](fix/airhockey_fix.py) | Script that fixes the CPU bug (the Japanese version uses it too) |
| `fix/airhockey.nes` | English ROM with only the bug fixed |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/airhockey_ja.py ja/airhockey_ja.nes
```

The text of the original ROM (`original/airhockey.nes`, md5 `a54d650449a987f389cad8ac4da3c90e`) is rewritten, and the bug that stops the CPU is fixed. Nothing else in the gameplay is changed.

- Menu text is a table of 8×8 tiles, so kana tile numbers are written in the same place
- Sprite text (TRAP, EXIT GAME, REMATCH, GOAL and REPLAY) keeps the same number of sprites; only the tiles and positions are changed
- The title screen's nametable (RLZ) is unpacked, 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added, and it is packed again. It does not fit in its original place, so it goes into free PRG space ($FE00–) and the pointer is updated
- The kana glyphs go into empty background and sprite tiles that are not used. Letters and digits use the original game's font

Kept in the original language: the logo (AIR HOCKEY), "© 2025 BLT GAMES", REV1A, and easy English that can be read as it is (1 PLAYER, 2 PLAYER, SCORE, 3/5/7 GOALS, COLOR and the color names, PAUSED, GAME OVER, DEMO).

## Translated text

| Original | Japanese |
|---|---|
| THEME | コート |
| ARCADE / SPACE / RETRO | アーケード / うちゅう / レトロ |
| SKILL | つよさ |
| EASY / NORMAL / HARD | かんたん / ふつう / むずかしい |
| EXIT GAME | ゲームを やめる |
| REMATCH | もういちど |
| TRAP!! (when the puck is held too long) | はんそく! |
| GOAL!! | ゴール!! |
| REPLAY | リプレイ |
| (added line) | にほんごばん (ひこうしき) |

## Fix for the CPU stopping

```
python3 fix/airhockey_fix.py fix/airhockey.nes
```

- The bug: in a one-player game (mostly on NORMAL and HARD), when the puck comes to rest in the right half of the CPU's side, the CPU stays stopped in front of the left wall and the game cannot continue. This is a bug in the author's game and happens in the original ROM too.
- The cause: `predict_puck_position()` (`original/src/air_hockey_drone.fab`), which works out where the CPU should aim, turns the puck's x into a signed 8.8 number (SF, −128 to 127.99) and passes it to `clamp_sf(x, 79, 177)`. When x is 128 or more it becomes negative (and so does 177), so the answer is always 79, the left wall.
- The fix: the two places that call this clamp for x (`jsr $FC53` at $D4C5 and $D510) are pointed at a small 38-byte routine ($FF20–, free PRG space) that compares the same arguments as unsigned numbers. The calculation of y and everything else is unchanged.
- The Japanese version ([`ja/airhockey_ja.py`](ja/airhockey_ja.py)) applies the same fix.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).

Copyright (c) 2025 Brandon Thacker.
