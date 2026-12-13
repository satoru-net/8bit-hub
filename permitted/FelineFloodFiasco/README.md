# Feline Flood Fiasco — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of **Feline Flood Fiasco**, an NES puzzle game about rescuing cats from a flooding building, with Japanese kana text added.

- Original game: **Feline Flood Fiasco**, by **IGW Games (Sarah Parker)** (Ludum Dare 50, 2022)
  - Source: https://github.com/potatolain/feline-flood-fiasco
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/felineflood_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783](https://github.com/potatolain/feline-flood-fiasco/tree/0b5f73b3378e19c72c494710dbd46c040a14d783) (the version we used, 2024-01-26)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/feline-flood-fiasco original
    git -C original checkout 0b5f73b3378e19c72c494710dbd46c040a14d783

The original ROM (md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) is not in that source. Save the one from the author's page or release as `original/felineflood.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `0b5f73b`, unmodified). Its license is `original/LICENSE` |
| `original/felineflood.nes` (not here) | The original ROM (the one used on 8BIT-HUB, md5 `88855f15d87d8a48e8f11fa81f1fa7bd`) |
| `ja/felineflood_ja.nes` | The Japanese ROM |
| [`ja/felineflood_ja.py`](ja/felineflood_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Glyphs (8×8). The kana, the symbols and the kanji 使 are from Misaki Gothic 2nd by Num Kadoma |

The original ROM has Retro Puzzle Maker data applied to it, so some text (for example "You have won!") differs slightly from the source.
The script reads the original ROM, not the source.

## How to build

```
python3 ja/felineflood_ja.py ja/felineflood_ja.nes
```

The script checks the md5 of the original ROM, then rewrites only the text. The gameplay is unchanged. The result is byte-for-byte the same every time you build it.

- The title, how-to-play and ending screens are nametables stored as they are in PRG; their characters are rewritten
- The text of the win screen, the pause menu and "Stuck?" is rewritten inside the original length of the PRG strings (the time is printed after "Your time:", so its length is kept; all 38 characters of "Stuck? ..." are written, so it is padded with spaces)
- The original game uses pattern table 0 for both background and sprites, and pattern table 1 is empty. Table 0 is copied there, only the background is pointed at it, and the kana are drawn where the hero's graphics are (the background does not use them). The sprite graphics are unchanged
- "Level:" at the top: the characters are changed where the program writes them one by one

Kept in the original language: "Ludum Dare #50 (04/22)", "Copyright 2022", and the tool name "NES Puzzle Maker / https://puzzle.nes.science".

## Translated text

| Original | Japanese |
|---|---|
| Feline Flood Fiasco! | ネコホテル おおみず そうどう! |
| Created With | 使ったツール: |
| Level: | レベル: |
| How To Play | あそびかた |
| Save the cats! | ねこを たすけよう! |
| Delay flowing water | みずの ながれを おくらせよう |
| Get to the exit alive! | ぶじに でぐちへ いこう! |
| - Paused - | - ポーズ - |
| Continue | つづける |
| Retry level | やりなおす |
| Stuck? Press start (enter) to reset. | うごけない? スタートで さいしょから やりなおせる |
| Congratulations! | おめでとう! |
| You escaped! | だっしゅつ せいこう! |
| Thank you for playing! | あそんで くれて ありがとう! |
| Cats saved: | たすけた ねこ: |
| Your time: | かかった じかん: |
| - You Escaped! - | - だっしゅつ せいこう! - |
| You managed to safely escape the flooded building with all of the cats,with seconds to spare. | ねこを ぜんぶ つれて、 / みずびたしの ホテルから / ぶじに にげだしました。 / あと すこしで / まにあわない ところでした! |
| - Congratulations! - | - おめでとう! - |
| (added line) | にほんごばん (ひこうしき) |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
