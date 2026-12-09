# Vaadivasal (வாடிவாசல்) — Japanese version (unofficial translation)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

An **unofficial Japanese translation** of the Tamil NES game **Vaadivasal (வாடிவாசல்)**, with its text in Japanese kana.
It is a game about *jallikattu*, the Tamil bull festival.

- Original game: **Vaadivasal**, by **Dinesh Richard**
  - Author's site: https://simulatedsphere.com
  - Source: https://github.com/DineshRichard/Vaadivasal-NES
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/vaadivasal_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781](https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781) (the version we used, 2026-10-06)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/DineshRichard/Vaadivasal-NES original
    git -C original checkout 8a1f6d9c91fb81b635ac30238291713635ed3781

The original ROM (md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) is not in that source. Save the one from the author's page or release as `original/vaadivasal.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `8a1f6d9`, unmodified). Its license is `original/LICENSE` |
| `original/vaadivasal.nes` (not here) | The original ROM |
| `ja/vaadivasal_ja.nes` | The Japanese ROM |
| [`ja/vaadivasal_ja.py`](ja/vaadivasal_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/vaadivasal_ja.py ja/vaadivasal_ja.nes
```

Only the text of the original ROM (`original/vaadivasal.nes`, md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) is rewritten. The gameplay is unchanged.

- Kana are written where the Tamil text was in the nametables of the 4 screens (title, arena, defeat, victory)
- The kana glyphs go into the tiles that held the Tamil text and into empty tiles. 「まけ」 ("Defeat") and 「かち!」 ("Victory!") are double size
- The author's logo (வாடிவாசல்) stays as it is. Its reading, 「ヴァーディヴァーサル」, is added below it

## Translated text

| Original (Tamil) | Meaning | Japanese |
|---|---|---|
| START'ஐ அழுத்தவும் | Press START | スタートを おしてね |
| உயிர் | Life | いのち |
| பிடிபட்ட காளை | Bulls caught | つかまえた うし |
| தோல்வி | Defeat | まけ |
| வெற்றி | Victory | かち! |
| (added line) | | ヴァーディヴァーサル (how to read the logo) |
| (added line) | | にほんごばん (ひこうしき) |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The Android app in `original/android/` includes parts under the GPL v2 (`original/android/NOTICE.md`).
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
