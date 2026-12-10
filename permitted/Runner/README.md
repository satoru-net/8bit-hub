# ZorchenRunner — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES game **ZorchenRunner** (runner.nes) with Japanese kana text added.

- Original game: **ZorchenRunner**, by **Zorchenhimer (Nick)**
  - Source: https://github.com/zorchenhimer/nes-runner
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/runner_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/zorchenhimer/nes-runner/tree/47537be0ccb8baeb8462547a1c08888ee2a6cfac](https://github.com/zorchenhimer/nes-runner/tree/47537be0ccb8baeb8462547a1c08888ee2a6cfac) (the version we used, 2019-06-25)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/zorchenhimer/nes-runner original
    git -C original checkout 47537be0ccb8baeb8462547a1c08888ee2a6cfac

The original ROM (md5 `1b208eb0cd261f343aedb36210a54c6a`) is not in that source. Save the one from the author's page or release as `original/runner.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the GitHub tag `v1`, commit `47537be`, "Final names added to the list", unmodified) |
| `original/runner.nes` (not here) | The original ROM (the one used on 8BIT-HUB). Building the `v1` source gives a ROM that is byte-for-byte the same |
| `ja/runner_ja.nes` | The Japanese ROM |
| [`ja/runner_ja.py`](ja/runner_ja.py) | Script that makes the Japanese version from the original ROM (all the translated text is in it) |
| [`fix/`](fix/) | Script and ROMs for the freeze fix (see below) |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

The latest commit on GitHub (`e6b5fe2`, 2020-04-29) has fixes made after `v1`, so it differs from the ROM on the site.
[`LICENSE`](LICENSE) is the MIT License text distributed with the original ROM (the same text as `LICENSE.md` on GitHub).

## How to build

```
python3 ja/runner_ja.py
```

It makes `ja/runner_ja.nes` from the original ROM (`original/runner.nes`, md5 `1b208eb0cd261f343aedb36210a54c6a`, MMC1, 64K PRG / 16K CHR).
The result is the same every time you build it (md5 `dbafa6c0f9fef4ab69ede0fb9d87a47f`).

- Almost all text in this game is pictures: rows of letters are drawn in the CHR tiles, and the code only lays those tiles out in order. So the rows of letters are redrawn as kana pictures. The tile numbers and lengths stay the same, so the code is unchanged
- The last tile of the heading row on the high score screen (`$39`, the S of "Score" in the HUD; the original ROM showed a stray "S" next to the heading) is made blank (1 byte)
- 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added to the title screen: the characters go into 14 empty tiles (`$B0–$BD`), and the loop that fills the title screen with 0 (`$C186`) is replaced with a routine (in free space in the fixed bank, `$F700–`) that does the same number of writes (576) but writes those tiles in 14 places on row 19. When the game returns to the title from game over, the sound driver runs right after this setup, so the routine takes exactly the same number of cycles as the original (2397). If it took longer, the sound registers would be written at a different time and the waveform would change slightly
- The gameplay, sound, random numbers (seeds) and saving are unchanged. With the same input as the original ROM in JSNES, we checked that the RAM of every frame (including the save RAM) and the sound are the same (three 15000-frame runs with random input, and scripted runs through every screen)

Kept in the original language: the logo "ZorchenRunner", "Score", "Game Over", "Twitch.tv/ Zorchenhimer" and people's names in the credits, and the seed entry screen (it has no text in the first place, only icons and digits).

## Translated text

| Original | Japanese |
|---|---|
| Start Game | スタート |
| Enter Seed | シードを いれる |
| High Scores (menu and high score screen) | ハイスコア |
| Credits | クレジット |
| (added line) | にほんごばん (ひこうしき) |
| Level Seed | コースの シード |
| Paused | ポーズ |
| Press Start | スタートを おしてね |
| Select to Retry | セレクトで リトライ |
| Player, garbage can, / and truck sprites by | プレイヤー、ゴミばこ、/ トラックの え |
| Music by | おんがく |

## Freeze fix (`fix/`)

Fix for the report "while jumping, partway through, it glitches".

- Symptom: starting a game from the title screen, the picture freezes at frame 504 of play (~8.4 s; music keeps
  playing, the score rows vanish and the street shifts). Same frame every time, whatever the input; players are
  usually mid-jump, hence the report. Also visible before that: the right half of the skyline is black and the first
  screen of the street has a 4-tile black "hole" (neither is real art). Games started with Select (retry) are fine.
- Cause: not a game bug as such, but the game combined with the site's emulator (JSNES). The title-to-game transition
  (`title_trans.asm`) draws nametable B (skyline, the first two street columns, attributes) at `$2800` under horizontal
  mirroring, then switches to vertical mirroring and uses it as `$2400`. On hardware that is the same CIRAM; JSNES keeps
  the two views in separate memory (`vramMem[$2800]` vs `vramMem[$2400]`) and does not move data when mirroring changes,
  so B is empty in game. Once the skyline has scrolled 168 px there is no background under sprite 0, and
  `WaitSpriteZero` waits forever for the sprite-0 hit.
- The author's later commits (`38187b9` fire sprite scroll, `e6b5fe2` skyline scroll while paused) are unrelated; a build
  of `e6b5fe2` freezes at the same frame in JSNES. So this is our own fix.
- Fix ([`fix/runner_fix.py`](fix/runner_fix.py), ROM patch): during the last transition phase (~34 NMIs where the screen only scrolls), each
  NMI copies 32 bytes: read from `$2800` (horizontal), switch to vertical, write the same bytes to `$2400`, switch back;
  32 NMIs copy the whole 1 KB. On hardware this rewrites CIRAM B with its own contents. `NMISubHandlers[8]` (`$C7AA`)
  points to the new NMI routine, and `Title_GameTrans`'s `jsr LoadFrameSubPointer` (`$C535`) goes through a tiny routine
  that zeroes the counter. 154 bytes of new code at `$FE00` in free fixed-bank space (clear of the Japanese patch at
  `$F700–$FA7B`); scratch RAM `$0700–$0720` (unused by the game).
- Build: `python3 fix/runner_fix.py` writes `fix/runner_fix.nes` (English, md5 `5b135b60b38b65ed446a0569dc035421`) and
  `fix/runner_ja_fix.nes` (the same patch on `ja/runner_ja.nes`, md5 `59d6cb65d1a03e370b45e6a86e2612e4`).
- Verified with JSNES: no freeze (sprite-0 hit occurs at all 512 skyline scroll values; the original ROM hangs at 249 of them, 168–416); skyline and street correct. The fixed ROM on JSNES renders every frame identically to
  the original ROM on a JSNES patched to keep nametable B across mirroring changes (i.e. hardware behaviour), English and
  Japanese, in a 3000-frame play run and a 15000-frame random-input run; game RAM matches too (only the new counter,
  stack leftovers and the NMI pointer differ). In two more 15000-frame random runs the two sides match until a game
  starts and then one of them starts one frame later (see caveat), after which they drift apart as expected.
  [`fix/before_after.png`](fix/before_after.png): before (top row) and after.
- Caveat: during those 32 transition frames the NMI runs ~1200 cycles longer, so the sound driver writes the APU a bit
  later in each of them. Notes and timing are the same but waveform phases shift, so audio hashes no longer match the
  original (inaudible). The very first game frame is heavy and sometimes takes two frames (already so in the original,
  depending on the exact cycle phase; nothing is drawn wrong, the status bar is not shown yet); the cycle shift can
  change whether that happens in a given run.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
