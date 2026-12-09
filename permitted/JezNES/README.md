# JezNES — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES puzzle game **JezNES** by **Taylor Woll**
(https://github.com/boingoing/jeznes, MIT license).
This is an unofficial translation, made with the author's permission (by email, reply of 2026-12-09; recorded 2026-12-10); it is not affiliated with the author.
Taylor said he would accept a pull request that adds Japanese as a build option; a draft is in `ja/upstream-pr/` (not opened yet).

- `original/` (not included here) holds the author's source at the latest release `v0.4.0-alpha` (`6554ee4`, same as main) and the official release ROM `jeznes.nes`.
  (Rebased from v0.3.0-alpha on 2026-12-10; the screen text is the same.)
- `ja/jeznes_ja.py` patches the original ROM into the Japanese one: `python3 ja/jeznes_ja.py ja/jeznes_ja.nes`.
  The four RLE nametables (title, playfield HUD, level up, game over) are unpacked, given kana text, repacked into free PRG space ($E000–)
  and re-pointed; kana glyphs (Misaki font, `ja/kana8.json`) go into unused background tiles $C0–$DF. No code or RAM changes.
  Simple English (1 PLAYER, 2 PLAYERS, LEVEL, SCORE, GAME OVER, PAUSE!), the logo and the copyright line stay as they are.
- `ja/upstream-pr/` holds a patch for upstream `main` (`6554ee4`) adding a `JEZNES_JAPANESE` CMake option / `compile.bat ja`,
  and a PR description draft. With the option off the ROM is unchanged.
- Play it at https://8bit-hub.satoru.net/run/jeznes_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4](https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4) (the version we used, 2023-08-21)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/boingoing/jeznes original
    git -C original checkout 6554ee4d5819852aaea0806705e050e8a76d66c4

The original ROM (md5 `5d6baca880b0b8067bbf2973c5af909b`) is not in that source. Save the one from the author's page or release as `original/jeznes.nes`.
