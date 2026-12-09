# Missing Lands — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **Missing Lands** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/missing-lands, MIT license), made in 48 hours for Ludum Dare 38.
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`f6394ce`) and the original ROM `missinglands.nes`
  (md5 `ea9600ffee6fec0a635d66975d296023`).
- `ja/missinglands_ja.py` patches the original ROM into the Japanese one (md5 `cde8194f770342a27a642bbb77cbbfc7`, reproducible):
  `python3 ja/missinglands_ja.py ja/missinglands_ja.nes`.
  All screen text is drawn with `put_str`; the string pool in PRG bank 0 ($8003–$8287) is repacked with Japanese strings
  and the string pointers (and, for centred lines, the nametable addresses) in the calls are updated.
  Kana glyphs (Misaki font, `ja/kana8.json`) go into free tiles of CHR bank 0 ($60–). The HUD labels "Health:" / "World Chunks:"
  are written tile by tile with immediate values, so those immediates now point at kana placed in free CHR bank 2 tiles
  that no level map uses. 「にほんごばん (ひこうしき)」 is shown under the title (row 9) by reusing the call that drew the last
  build-info line ("Commit counter: 45"), which is therefore no longer shown.
  The title "- Missing Lands -", "GAME OVER!" and the build info stay in English. Gameplay is unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/missinglands_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87](https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87) (the version we used, 2024-01-26)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/missing-lands original
    git -C original checkout f6394cec82c3d3f7fdd9fc141ed7f029efd6df87

The original ROM (md5 `ea9600ffee6fec0a635d66975d296023`) is not in that source. Save the one from the author's page or release as `original/missinglands.nes`.
