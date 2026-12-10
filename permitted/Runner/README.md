# ZorchenRunner — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **ZorchenRunner** (runner.nes) by **Zorchenhimer (Nick)**
(source https://github.com/zorchenhimer/nes-runner, MIT license, see `LICENSE`).
This is an unofficial translation, made with the author's permission (by email); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at tag `v1` (commit `47537be`, "Final names added to the list"), plus the original ROM
  `runner.nes` (md5 `1b208eb0cd261f343aedb36210a54c6a`, the ROM used on 8BIT-HUB). Building `v1` reproduces this ROM byte for byte;
  the latest commit `e6b5fe2` (2020-04-29) has later fixes and does not match it.
- `ja/runner_ja.py` patches the original ROM into `ja/runner_ja.nes` (reproducible, md5 `dbafa6c0f9fef4ab69ede0fb9d87a47f`):
  - nearly all text in this game is pre-drawn in CHR as strips of tiles that the code lays out in order; those strips are redrawn
    with kana (Misaki font, `ja/kana8.json`), keeping the same tile numbers and lengths, so no code changes are needed for them;
  - the high-score header row loses its stray 10th tile (`$39`, the "S" of the HUD's "Score", shown after "High Scores" in the original);
  - "にほんごばん (ひこうしき)" ("Japanese version (unofficial)") is added under the logo: 14 glyphs go into blank tiles `$B0–$BD`,
    and the loop at `$C186` that clears rows 12–29 of the title nametable is replaced by a routine in free fixed-bank space (`$F700`)
    that does the same 576 writes but writes those tiles on row 19, in exactly the same number of cycles (2397). This matters because
    when returning to the title from game over, title init runs inside the NMI right before the sound driver; extra cycles there would
    shift the APU register writes and change the waveform phase.
  - Gameplay, sound, RNG/seeds and saving are unchanged: with JSNES and identical inputs, per-frame RAM (including save RAM) and audio
    hashes match the original (three 15000-frame random-input runs and scripted runs through every screen).
- Kept in English: the "ZorchenRunner" logo, "Score", "Game Over", the "Twitch.tv/ Zorchenhimer" credit and people's names; the seed
  entry screen has no text.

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
- Fix (`fix/runner_fix.py`, ROM patch): during the last transition phase (~34 NMIs where the screen only scrolls), each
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
  `fix/before_after.png`: before (top row) and after.
- Caveat: during those 32 transition frames the NMI runs ~1200 cycles longer, so the sound driver writes the APU a bit
  later in each of them. Notes and timing are the same but waveform phases shift, so audio hashes no longer match the
  original (inaudible). The very first game frame is heavy and sometimes takes two frames (already so in the original,
  depending on the exact cycle phase; nothing is drawn wrong, the status bar is not shown yet); the cycle shift can
  change whether that happens in a given run.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/runner_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/zorchenhimer/nes-runner/tree/47537be0ccb8baeb8462547a1c08888ee2a6cfac](https://github.com/zorchenhimer/nes-runner/tree/47537be0ccb8baeb8462547a1c08888ee2a6cfac) (the version we used, 2019-06-25)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/zorchenhimer/nes-runner original
    git -C original checkout 47537be0ccb8baeb8462547a1c08888ee2a6cfac

The original ROM (md5 `1b208eb0cd261f343aedb36210a54c6a`) is not in that source. Save the one from the author's page or release as `original/runner.nes`.
