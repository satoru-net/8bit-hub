# Closing In: Barney's Daring Escape — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **Closing In: Barney's Daring Escape** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/daring-escape, MIT license), made for Ludum Dare 42.
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`88efb87`) and the original ROM `daringescape.nes` (md5 `db66ba50a468adca8955ec41555c81c2`).
- `ja/daringescape_ja.py` patches the original ROM into the Japanese one (md5 `e6599a597498d2b491fb41bede745133`): `python3 ja/daringescape_ja.py ja/daringescape_ja.nes`.
  Kana glyphs (Misaki font, `ja/kana8.json`) go into the unused tiles $60–$DF of the menu CHR bank and are written as character codes $80–$FF
  (the engine draws character code − 0x20). Strings are overwritten in place; the one that does not fit (「いいえ」) moves to free space in PRG bank 2 ($BE20–)
  and its caller's pointer is updated. All dialogue (30 × 3 characters per page) fits in the original space.
  A small routine chained after the "Press Start" put_str writes 「にほんごばん (ひこうしき)」 on the title screen.
- Kept in English: the title, the copyright / @igwgames / Ludum Dare lines, Game Over, credit names and tool names, URLs, and the developer crash screen. Gameplay is unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/daringescape_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d](https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d) (the version we used, 2024-01-26)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/daring-escape original
    git -C original checkout 88efb873cd6bc2e6d8f8dea8a100576e7c3a232d

The original ROM (md5 `db66ba50a468adca8955ec41555c81c2`) is not in that source. Save the one from the author's page or release as `original/daringescape.nes`.
