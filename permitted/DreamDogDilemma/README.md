# Dream Dog Dilemma — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES Ludum Dare 49 game **Dream Dog Dilemma** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/dream-dog-dilemma, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`e573a65`) and the original ROM `dreamdog.nes`
  (md5 `023acd1323f8dfa0fd753b2a76d507b6`).
- `ja/dreamdog_ja.py` patches the original ROM into the Japanese one (reproducible; md5 `cbb71ad3ef9eb24106b6687e702a7048`):
  `python3 ja/dreamdog_ja.py ja/dreamdog_ja.nes`.
  - 87 kana glyphs (Misaki font, `ja/kana8.json`) go into tiles of CHR bank 0 (the menu/text bank) that no screen uses
    ($60–$DF minus the title picture). $E0–$FF are left alone, since the "corrupted text" effect can show them.
  - All 18 NPC dialogues and the put_str strings are rewritten in place (same length or shorter, same number of pages).
  - The story, epilepsy-warning and ending screens are RLE nametables, decoded, edited and re-packed into their original space.
  - The title screen gains the line 「にほんごばん (ひこうしき)」 and no longer fits, so it is stored in the zero fill at the end
    of the fixed bank ($F710, after DATA and before DMC) and the single `vram_unrle(title)` pointer is redirected.
- Kept in English: the logo, "Made for Ludum Dare 49", the credits screen, "- Paused -", the HUD "Layer 1" label
  (it is drawn from tiles in every terrain CHR bank), the error screen, and the unused corruptionText strings. Gameplay is unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/dreamdog_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717](https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717) (the version we used, 2025-08-06)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/dream-dog-dilemma original
    git -C original checkout e573a6544895084fb48811733731361f2fa76717

The original ROM (md5 `023acd1323f8dfa0fd753b2a76d507b6`) is not in that source. Save the one from the author's page or release as `original/dreamdog.nes`.
