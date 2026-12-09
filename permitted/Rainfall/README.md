# Rainfall — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of **Rainfall**, an NES game about catching raindrops, with Japanese kana text added.

- Original game: **Rainfall**, by **Benjamin Bossa**, music by **Thomas PONS** (as written in the game's credits)
  - Source: https://github.com/bbossa/rainfall_nes
  - License chosen by the author for the original game: CC0 1.0 (public domain) (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- This is a ROM for Europe (PAL).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/rainfall_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301](https://github.com/bbossa/rainfall_nes/tree/84350fd9ff4fe4e454eb5f44b4e1ace428346301) (the version we used, 2026-03-06)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/bbossa/rainfall_nes original
    git -C original checkout 84350fd9ff4fe4e454eb5f44b4e1ace428346301

The original ROM is `bin/rainfall.nes` in that source (md5 `8b5ed881df58f067c1e8cb1f88e9d22d`).

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `84350fd`, unmodified). Its license is `original/LICENSE` |
| `original/bin/rainfall.nes` (not here) | The original ROM (it comes with the source; the same as the one used on 8BIT-HUB. Building the source with ca65 / ld65 gives the same bytes) |
| `ja/rainfall_ja.nes` | The Japanese ROM |
| [`ja/rainfall_ja.py`](ja/rainfall_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/rainfall_ja.py ja/rainfall_ja.nes
```

Only the text of the original ROM (`original/bin/rainfall.nes`, md5 `8b5ed881df58f067c1e8cb1f88e9d22d`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `3caf0a8bd979c3e88803484506cee41f`.

- Title screen: a string that replaces "PRESS START TO BEGIN" goes into free PRG space ($9D00–), and the place that reads it (`lda #<` / `lda #>`) is pointed there. With spaces in between, it shows 「スタートで はじめる」 ("Press START to begin") on row 20 and 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") on row 24 (written while the screen is off)
- "MAX  :" on the score line and the credit headings "NES Game:" and "Musics  :" are rewritten in place
- The kana glyphs and ( ) go into empty, unused tiles ($80–) of the background pattern table

Kept in the original language: the title "R A I N  F A L L", and "SCORE:", "S T A G E", "P A U S E" and "G A M E  O V E R", which are easy English. In the credits, "C R E D I T", "R A I N F A L L" and the names (Benjamin BOSSA, Thomas PONS) also stay.

## Translated text

| Original | Japanese |
|---|---|
| PRESS START TO BEGIN | スタートで はじめる |
| MAX (best score) | さいこう |
| NES Game: (credits) | ゲーム : |
| Musics : (credits) | おんがく : |
| (added line) | にほんごばん (ひこうしき) |

## License

The original game is under the **CC0 1.0 (public domain)** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
