# Ghosts And Graves — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) translation of the NES puzzle game **Ghosts And Graves** by **Anthony Bongers**
(https://github.com/AnthonyBongers/GhostsAndGraves, https://bongers.ca/, The Unlicense).
Made with the author's permission (by email, 2026-12-09); not affiliated with the author.
`original/` (not included here) holds the author's source at tag `release_1.0.3`; `ja/gg_ja.py` patches the original ROM into the Japanese one.
Play it at https://8bit-hub.satoru.net/run/ghostsgraves_ja .

Kana glyphs: [Misaki font](https://littlelimit.net/misaki.htm) by Num Kadoma.

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4](https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4) (the version we used, 2025-11-21)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/AnthonyBongers/GhostsAndGraves original
    git -C original checkout 73551ab5cfc3414f4227f156762ebaf5aa87b8b4

The original ROM (md5 `c4c595891e98a420384c9a45e711a392`) is not in that source. Save the one from the author's page or release as `original/ghostsgraves.nes`.
