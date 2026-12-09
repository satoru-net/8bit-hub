# Gruniożerca — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

The NES falling-object action game **Gruniożerca**, with its Polish text translated into Japanese kana.

- Original game: **Gruniożerca**, by **Łukasz Kur** and **Ryszard Brzukała** (emunes.pl)
  - Source: https://github.com/arhneu/gruniozerca
  - License chosen by the author for the original game: The Unlicense (`LICENSE`). The licensing rights belong to the original author
  - Music: **Ozzed**, licensed under CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/). Not one byte of the music data is changed in this Japanese version
- This Japanese version was made with permission to translate from **Arkadiusz Kamiński**, the owner of the repository (arhneu/gruniozerca), by email on 2026-12-09. It is an unofficial translation and is not affiliated with the original authors.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/gruniozerca_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149](https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149) (the version we used, 2017-02-08)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/arhneu/gruniozerca original
    git -C original checkout 42e94aa976af2230b43876f8c7aebd34a70a9149

The original ROM is `grunio.nes` in that source (md5 `5651506f011490c3b4844c75bef5f304`).

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `42e94aa`, unmodified). Its license is `original/LICENSE` |
| `original/grunio.nes` (not here) | The original ROM (it comes with the source; the same as the one used on 8BIT-HUB) |
| `ja/gruniozerca_ja.nes` | The Japanese ROM |
| [`ja/gruniozerca_ja.py`](ja/gruniozerca_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/gruniozerca_ja.py ja/gruniozerca_ja.nes
```

Only the text of the original ROM (`original/grunio.nes`, md5 `5651506f011490c3b4844c75bef5f304`) is rewritten. The gameplay is unchanged.

- Text is stored as "PPU address, length, characters …". All of it is rewritten in kana at the same address and length (padded with spaces). The amount of data sent to the screen is the same as the original, so the timing is the same too
- The text in the title screen's nametable (Title.nam) is rewritten, and 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added
- The big "NOWY GRUNIOREKORD" on the new-record screen becomes big kana, 「しんきろく!」 ("New record!"), outlined in the same style as the original letters
- The "MLEM!" speech bubble on the new-record screen (a sprite picture) is redrawn as 「ペロッ!」
- The kana glyphs go into empty tiles ($B1–) of pattern table 0. Letters, digits and symbols use the original game's font
- The script checks that the music data (5 songs and the sound engine) is unchanged

Kept in the original language: the logo (GRUNIOŻERCA), the names (ŁUKASZ KUR, RYSZARD BRZUKAŁA, EMUNES.PL 2016, OZZED, ARCHON, GREM, QZAK), "CC BY-SA 3.0", and easy English (PRESS START, HI-SCORE, GAME OVER).

## Translated text

| Original (Polish) | Japanese |
|---|---|
| EMUNES.PL DLA / GRAMYTATYWNIE | EMUNES.PL から / GRAMYTATYWNIE へ |
| EDYCJA ULTRA LIMITOWANA | ウルトラ げんていばん |
| DOBRE SERCE OKAZALI: | やさしい こころの ひとたち: |
| ARCHON, GREM I QZAK | ARCHON, GREM と QZAK |
| PAUZA | ポーズ |
| GRATULACJE! | おめでとう! |
| NOWY GRUNIOREKORD (big letters) | しんきろく! (big letters) |
| MLEM! (speech bubble) | ペロッ! |
| AUTORZY: | つくった ひと: |
| MUZYKĘ SKOMPONOWAŁ: | きょくを つくった ひと: |
| NA LICENCJI CC BY-SA 3.0 | CC BY-SA 3.0 ライセンス |
| (added line) | にほんごばん (ひこうしき) |

This game was made for a charity auction (GRAMYTATYWNIE is the name of the group).

## License

The original game is under the **Unlicense** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The music (by Ozzed) stays under **CC BY-SA 3.0**.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
