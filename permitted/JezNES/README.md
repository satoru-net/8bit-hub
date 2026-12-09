# JezNES — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES area-claiming puzzle game **JezNES** with Japanese kana text added.

- Original game: **JezNES**, by **Taylor Woll**
  - Source: https://github.com/boingoing/jeznes
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, reply of 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- The author, Taylor, told us that a pull request adding Japanese as a build option would be accepted. A draft of it is in [`ja/upstream-pr/`](ja/upstream-pr/) (not sent yet).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/jeznes_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4](https://github.com/boingoing/jeznes/tree/6554ee4d5819852aaea0806705e050e8a76d66c4) (the version we used, 2023-08-21)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/boingoing/jeznes original
    git -C original checkout 6554ee4d5819852aaea0806705e050e8a76d66c4

The original ROM (md5 `5d6baca880b0b8067bbf2973c5af909b`) is not in that source. Save the one from the author's page or release as `original/jeznes.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest release `v0.4.0-alpha`, commit `6554ee4` = main). Its license is `original/License.txt` |
| `original/jeznes.nes` (not here) | The original ROM (`jeznes.nes` from the author's v0.4.0-alpha release, unmodified) |
| `ja/jeznes_ja.nes` | The Japanese ROM |
| [`ja/jeznes_ja.py`](ja/jeznes_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/upstream-pr/`](ja/upstream-pr/) | A patch that adds a "Japanese build" to the author's repository (main, `6554ee4`), and a draft of the PR description |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/jeznes_ja.py ja/jeznes_ja.nes
```

Only the text of the original ROM (`original/jeznes.nes`, md5 `5d6baca880b0b8067bbf2973c5af909b`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `7f35786cad4b1fa1affe12090d79923a`.
(On 2026-12-10 it was rebuilt from v0.4.0-alpha instead of v0.3.0-alpha. The text on the screens is the same.)

- The 4 screens (title, play screen, level clear, game over) are nametables compressed with neslib's RLE. They are unpacked, the text is rewritten, and they are packed again into free PRG space ($E000–); the places that read them (`lda #<` / `ldx #>`) are pointed there
- The kana glyphs go into empty, unused tiles ($C0–$DF) of the background pattern table
- Numbers are written in the same places as in the original, so the program is unchanged. No RAM is used either

Kept in the original language: "1 PLAYER", "2 PLAYERS", "LEVEL", "SCORE", "GAME OVER" and "PAUSE!", which are easy English, as well as the logo (JEZ NES) and "© 2023 BOINGOING".

## Translated text

| Original | Japanese |
|---|---|
| CLEAR% | けした% |
| LIVES | のこり |
| TARGET | もくひょう |
| COMPLETE! | クリア! |
| LIFE BONUS | のこり ボーナス |
| CLEAR BONUS | けした ボーナス |
| CONTINUE | つづける |
| RETRY | もういちど |
| QUIT | やめる |
| (added line) | にほんごばん (ひこうしき) |

## Patch for the author (`ja/upstream-pr/`)

- `jeznes-japanese-build-option.patch`: apply it to main (`6554ee4`, v0.4.0-alpha) with `git apply`. `cmake -DJEZNES_JAPANESE=ON` (or `compile.bat ja`) then builds `jeznes_ja.nes`. With the option off, the ROM is byte-for-byte the same as before
- If it is merged, it becomes the author's own version, so the title screen only says 「にほんごばん」 ("Japanese version"), without 「(ひこうしき)」 ("(unofficial)")
- `PR.md`: a draft of the PR title and description (in English)

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
