# Rainfall — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **Rainfall** by **Benjamin Bossa**, music by **Thomas PONS** (as credited in the game)
(https://github.com/bbossa/rainfall_nes, CC0 1.0).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author. It is a PAL ROM.

- `original/` (not included here) holds the author's source at the latest commit (`84350fd`) including the ROM `bin/rainfall.nes`
  (identical to the one on 8BIT-HUB; rebuilding the source with ca65/ld65 gives the same bytes).
- `ja/rainfall_ja.py` patches the original ROM into the Japanese one: `python3 ja/rainfall_ja.py ja/rainfall_ja.nes`.
  The title text pointer is moved to a new string in free PRG space ($9D00) that writes 「スタートで はじめる」 on row 20 and
  「にほんごばん (ひこうしき)」 on row 24 (while rendering is off). "MAX" on the score line and the credit labels are rewritten in place.
  Kana glyphs and ( ) (Misaki font, `ja/kana8.json`) go into unused background tiles $80–.
  The title "R A I N  F A L L", SCORE, STAGE, PAUSE, GAME OVER, the CREDIT heading and the names stay as they are. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/rainfall_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301](https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301) (the version we used, 2026-03-06)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/bbossa/rainfall_nes original
    git -C original checkout 84350fd9ff4fe4e454eb5f44b4e1ace428346301

The original ROM is `bin/rainfall.nes` in that source (md5 `8b5ed881df58f067c1e8cb1f88e9d22d`).
