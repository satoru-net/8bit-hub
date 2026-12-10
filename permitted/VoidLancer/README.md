# VOID LANCER — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES vertical shooter **VOID LANCER** by **Riyoway**
(source https://github.com/Riyoway/void-lancer-nes, MIT license: https://github.com/Riyoway/void-lancer-nes/blob/main/LICENSE).
This is an **unofficial Japanese translation**, made with the author's permission (by email); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at commit `3eb8753` ("Initial release v1.0.0"), plus the original ROM `voidlancer.nes`
  (md5 `811d61262ed7bd778f20727360b1ed8e`). Building that commit with `python3 tools/build.py` gives a byte-identical ROM.
- `ja/voidlancer_ja.py` patches the original ROM into the Japanese one: `python3 ja/voidlancer_ja.py ja/voidlancer_ja.nes`
  (reproducible, md5 `175b1e360be16d135371315897518a41`). Only nametable bytes and background CHR are changed; no code is touched:
  - text tiles are ASCII codes; 50 kana glyphs (Misaki font, `ja/kana8.json`) go into background tiles that no screen uses
    (duplicate lowercase letters, unused punctuation and digits);
  - the title, game-over and mission-complete nametables get the Japanese text (including PRESS START → スタートを おしてね) on the same rows, centred; the title screen
    gains a line 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") on row 25; on the win screen the left frame tile
    that "MISSION COMPLETE" used to cover is restored;
  - the program never reads CHR and only copies nametables to the PPU, so behaviour is unchanged. Checked in JSNES with identical
    inputs (title idle, play to game over, retry, play to the ending): RAM every frame and the audio stream are identical to the
    original, and gameplay frames are pixel-identical.
- Kept in English: the "VOID LANCER" logo, START, 1 PLAYER, FINAL SCORE and "// 01" (simple English that Japanese
  players read as is).

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/voidlancer_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b](https://github.com/Riyoway/void-lancer-nes/tree/3eb87532f11d30dba2b7a8e3832a52213ab6b62b) (the version we used, 2026-09-06)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/Riyoway/void-lancer-nes original
    git -C original checkout 3eb87532f11d30dba2b7a8e3832a52213ab6b62b

The original ROM (md5 `811d61262ed7bd778f20727360b1ed8e`) is not in that source. Save the one from the author's page or release as `original/voidlancer.nes`.
