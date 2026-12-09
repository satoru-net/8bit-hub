# Gruniożerca — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) translation of the Polish text in the NES game **Gruniożerca** by **Łukasz Kur** and **Ryszard Brzukała** of emunes.pl
(https://github.com/arhneu/gruniozerca, The Unlicense).
Music by **Ozzed**, licensed under CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/); the music data is left byte-for-byte unchanged.
This is an unofficial translation, made with permission from Arkadiusz Kamiński, owner of the arhneu repository (by email, 2026-12-09); it is not affiliated with the authors.

- `original/` (not included here) holds the authors' source at the latest commit (`42e94aa`) and the original ROM (`grunio.nes`).
- `ja/gruniozerca_ja.py` patches the original ROM into the Japanese one: `python3 ja/gruniozerca_ja.py ja/gruniozerca_ja.nes`.
  Every text string is rewritten in place with the same address and length (padded with spaces), so the per-frame PPU upload and timing are unchanged.
  The title nametable gets 「にほんごばん (ひこうしき)」; the big "NOWY GRUNIOREKORD" banner becomes big outlined kana 「しんきろく!」;
  the "MLEM!" speech bubble sprite is redrawn as 「ペロッ!」. Kana (Misaki font, `ja/kana8.json`) go into unused tiles from $B1.
  The logo, names, "CC BY-SA 3.0" and simple English (PRESS START, HI-SCORE, GAME OVER) are kept. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/gruniozerca_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149](https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149) (the version we used, 2017-02-08)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/arhneu/gruniozerca original
    git -C original checkout 42e94aa976af2230b43876f8c7aebd34a70a9149

The original ROM is `grunio.nes` in that source (md5 `5651506f011490c3b4844c75bef5f304`).
