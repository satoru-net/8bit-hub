# Feline Flood Fiasco — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES puzzle game **Feline Flood Fiasco** (Ludum Dare 50) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/feline-flood-fiasco, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`0b5f73b`) and the original ROM `felineflood.nes`
  (md5 `88855f15d87d8a48e8f11fa81f1fa7bd`; it is the Retro Puzzle Maker build, so some strings differ from the source).
- `ja/felineflood_ja.py` patches the original ROM into the Japanese one: `python3 ja/felineflood_ja.py ja/felineflood_ja.nes`.
  It checks the input md5 and is reproducible. It rewrites the raw nametables (title, how-to-play, ending) and the
  put_str strings (win screen, pause, the "Stuck?" hint) in place, keeping lengths where the code relies on them.
  The original uses pattern table 0 for both background and sprites and leaves table 1 empty; the patch copies table 0 to table 1,
  points the background at it, and draws the kana glyphs (Misaki font, `ja/kana8.json`) over tiles the background does not use.
  Sprites and gameplay are unchanged.
- "Ludum Dare #50 (04/22)", "Copyright 2022" and the tool name "NES Puzzle Maker / https://puzzle.nes.science" stay in English.
- Play it at https://8bit-hub.satoru.net/run/felineflood_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783](https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783) (the version we used, 2024-01-26)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/feline-flood-fiasco original
    git -C original checkout 0b5f73b3378e19c72c494710dbd46c040a14d783

The original ROM (md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) is not in that source. Save the one from the author's page or release as `original/felineflood.nes`.
