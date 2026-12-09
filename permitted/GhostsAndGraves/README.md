# Ghosts And Graves — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

The NES puzzle game **Ghosts And Graves**, translated into Japanese kana.

- Original game: **Ghosts And Graves**, by **Anthony Bongers**
  - Author's site: https://bongers.ca/
  - Source: https://github.com/AnthonyBongers/GhostsAndGraves
  - License chosen by the author for the original game: The Unlicense (public domain) (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate and modify the game from the author (by email, 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/ghostsgraves_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4](https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4) (the version we used, 2025-11-21)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/AnthonyBongers/GhostsAndGraves original
    git -C original checkout 73551ab5cfc3414f4227f156762ebaf5aa87b8b4

The original ROM (md5 `c4c595891e98a420384c9a45e711a392`) is not in that source. Save the one from the author's page or release as `original/ghostsgraves.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the GitHub tag `release_1.0.3`, unmodified). Its license is `original/LICENSE` |
| `original/ghostsgraves.nes` (not here) | The original ROM (release 1.0.3) |
| `ja/ghostsgraves_ja.nes` | The Japanese ROM |
| [`ja/gg_ja.py`](ja/gg_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/gg_ja.py ja/ghostsgraves_ja.nes
```

Only the text of the original ROM (`original/ghostsgraves.nes`, md5 `c4c595891e98a420384c9a45e711a392`) is rewritten. The gameplay is unchanged.

- The 14 how-to-play pages and the all-clear screen: the nametable (RLE) is unpacked, the English text is erased, kana are written, and it is packed again
- The tiles of the English letters (A–Z) are used for kana
- The End / Time / World / TUTORIAL / GREAT / TIME UP pictures are redrawn as kana pictures of the same size
- A small routine that writes 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") at the bottom of the title screen goes into free PRG space ($F7C7–)

Kept in the original language: the author's logo, bongers.ca, and the picture of the SEL button.

## License

The original game is under the **Unlicense (public domain)** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
