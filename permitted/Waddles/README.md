# Waddles the Duck — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES platformer **Waddles the Duck** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/waddles-the-duck, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`e093e49`) and the original ROM `waddles.nes` (md5 `055b4c234f2a96273e015a815d6aa9cd`).
- `ja/waddles_ja.py` patches the original ROM into the Japanese one: `python3 ja/waddles_ja.py ja/waddles_ja.nes` (output md5 `98b1de2974c0a84739187b56d8547405`, reproducible).
  - The story screens (intro and both endings) are PackBits nametables; their text rows are rewritten in kana and repacked in place.
  - The title nametable gets a line 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") and is moved to free space in the fixed bank.
  - The game uses CHR RAM, so the kana glyphs (Misaki font, `ja/kana8.json`) live in free PRG space and small routines in the fixed bank copy them
    to VRAM right after `load_menu` (intro, title and ending only; not the READY! screen) and after `load_graphics_data`
    (in-game, into tiles $80–$BF, which are never displayed during play). No RAM is used.
  - The professor's dialogue is replaced in place (same length).
- The logo, copyright line, credits, and easy English words (READY!, GEMS, LEVEL, PRESS START, PAUSE) stay in English. Gameplay is unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/waddles_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c](https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c) (the version we used, 2025-08-06)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/waddles-the-duck original
    git -C original checkout e093e4980058970444d6661cb3fec8bc4ecd7d4c

The original ROM (md5 `055b4c234f2a96273e015a815d6aa9cd`) is not in that source. Save the one from the author's page or release as `original/waddles.nes`.
