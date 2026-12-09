# FINes — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

The NES aquarium game **FINes**, translated into Japanese kana.

- Original game: **FINes**, by **Adam Gastineau** (music: Erithe)
  - Source: https://github.com/agg23/FINes
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- The author says that this game is still a work in progress (not finished).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/fines_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c](https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c) (the version we used, 2021-02-28)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/agg23/FINes original
    git -C original checkout 1e7bc43bfeee67198d2dc21dcbf625552ce8866c

The original ROM (md5 `ee6d6e24e0dcf659da8b919fda3eb853`) is not in that source. Save the one from the author's page or release as `original/fines.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `1e7bc43`, unmodified). Its license is `original/LICENSE` |
| `original/fines.nes` (not here) | The original ROM (the one used on 8BIT-HUB) |
| `ja/fines_ja.nes` | The Japanese ROM |
| [`ja/fines_ja.py`](ja/fines_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/fines_ja.py ja/fines_ja.nes
```

Only the text of the original ROM (`original/fines.nes`, md5 `ee6d6e24e0dcf659da8b919fda3eb853`) is rewritten. The gameplay is unchanged.

- Text is written in the same place at the same length as the original (padded with spaces), so the lengths in the code do not change. In two-line text the line break is at the same position too, so writing the text takes the same time as in the original
- Kana glyphs go into CHR bank 1 (menus) and banks 0/2/3 (title, tank), in letter tiles that are no longer needed after the translation, empty tiles, and plant tiles that never appear on that bank's screens
- Title screen: the loop that draws the top border is made faster, and the time saved is used to write 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)"). The rest is filled with waiting so that it takes exactly the same time as the original (the code is in free PRG space, $F700–)

Kept in the original language: the logo (FINes), "NESDev Comp 2021 Edition", "Music by Erithe", the big game-over logo (fin), and easy English (Page, Day, Back, H:, CO2:).

## Translated text

| Original | Japanese |
|---|---|
| Spectating aquarium / (ST)+(SE) to exit | すいそうを ながめる / (ST)+(SE) で もどる |
| Placing plant | みずくさを おく |
| Owned Fish: Page / Owned Fish: None | かっている さかな Page / さかなは いません |
| Dead | しんだ |
| Sex: Male / Female | オス / メス |
| Age: / Owned for: / 25 days | とし: / かってから: / 25にち |
| Coloring: Dull / Fair / Average / Colorful / Vibrant | いろ: くすんだ / まあまあ / ふつう / きれい / あざやか |
| Source: Purchased / Bred | どこから: おみせ / うまれた |
| Health: / Hunger: / Deceased | けんこう: / おなか: / しんでいる |
| Sell | うる |
| Dispose of body | すいそうから だす |
| Aquarium statistics | すいそうの ようす |
| Ammonia: / Oxygen: | アンモニア: / さんそ: |
| Total time: / Total fish: / Total plants: | じかん: / さかなの かず: / みずくさの かず: |
| Income: / Expenses: / Sales: / Daily bonus: | しゅうにゅう: / ししゅつ: / うりあげ: / まいにちの ボーナス: |
| Fish / Plants (shop) | さかな / みずくさ |
| Any / M/F (prices) | どれか / えらぶ |
| Coming soon | じゅんび ちゅう |
| No room | ばしょが ない |
| Tetra / Rasbora / Cory / Betta | テトラ / ラスボラ / コリ / ベタ |
| Rotala / Anubias / M. Sword / S.taria / A. Sword / Marimo | ロタラ / アヌビアス / ミクロソード / サジタリア / アマゾンソード / マリモ |
| Better luck next time | ざんねん! また がんばろう |
| High ammonia harms fish the most | アンモニアが おおいと さかなが よわるよ |
| Oxygen levels need to be kept within a range | さんその りょうは おおすぎず すくなすぎず |
| (added line) | にほんごばん (ひこうしき) |

"Any" is the price when you cannot choose male or female, and "M/F" is the price when you can.
コリ (Cory, short for Corydoras) was shortened to fit in 4 characters.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).

Copyright (c) 2021 Adam Gastineau.
