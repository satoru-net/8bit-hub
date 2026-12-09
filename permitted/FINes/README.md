# FINes — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) translation of the NES aquarium game **FINes** by **Adam Gastineau**
(https://github.com/agg23/FINes, MIT license; music by Erithe).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.
The author notes that the game is unfinished.

Copyright (c) 2021 Adam Gastineau. See `LICENSE`.

- `original/` (not included here) holds the author's source at the latest commit (`1e7bc43`) and the original ROM used on 8BIT-HUB.
- `ja/fines_ja.py` patches the original ROM into the Japanese one: `python3 ja/fines_ja.py ja/fines_ja.nes`.
  Every string is rewritten in place with the same length (padded with spaces; line breaks kept at the same index),
  so the code and its timing are unchanged. Kana glyphs (Misaki font, `ja/kana8.json`) go into CHR bank 1 (menus)
  and banks 0/2/3 (title, tank), in letter tiles no longer used, empty tiles, and plant tiles never shown in that bank.
  On the title screen, the loop that draws the top border is made faster and the saved time is used to write
  「にほんごばん (ひこうしき)」, padded with a delay to the exact original cycle count (code in free PRG space at $F700).
  The FINes logo, "NESDev Comp 2021 Edition", "Music by Erithe", the big "fin" game-over logo
  and simple English words (Page, Day, Back, H:, CO2:) stay in English. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/fines_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c](https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c) (the version we used, 2021-02-28)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/agg23/FINes original
    git -C original checkout 1e7bc43bfeee67198d2dc21dcbf625552ce8866c

The original ROM (md5 `ee6d6e24e0dcf659da8b919fda3eb853`) is not in that source. Save the one from the author's page or release as `original/fines.nes`.
