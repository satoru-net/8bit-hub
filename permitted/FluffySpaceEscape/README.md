# Fluffy Space Escape — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of **Fluffy Space Escape**, an NES puzzle game where you carry gems to power teleporters and get a rabbit home, with Japanese kana text added.

- Original game: **Fluffy Space Escape**, by **IGW Games (Sarah Parker)** (made for Ludum Dare 40)
  - Source: https://github.com/potatolain/ld40
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/fluffyspace_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d](https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d) (the version we used, 2024-01-26)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/ld40 original
    git -C original checkout 902369363a1f539f193f9f858297e7ec8616d21d

The original ROM (md5 `f24fb1ba0e886741f4a73276bfed5d1a`) is not in that source. Save the one from the author's page or release as `original/fluffyspace.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `9023693`, unmodified) |
| `original/fluffyspace.nes` (not here) | The original ROM (the one used on 8BIT-HUB) |
| `ja/fluffyspace_ja.nes` | The Japanese ROM |
| [`ja/fluffyspace_ja.py`](ja/fluffyspace_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/fluffyspace_ja.py ja/fluffyspace_ja.nes
```

Only the text of the original ROM (`original/fluffyspace.nes`, md5 `f24fb1ba0e886741f4a73276bfed5d1a`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `ad896b4315b60cd93fddb934d468bcd0` (the same every time you build it).

- The text is written with `put_str`. The new text goes into free space in PRG bank 0 ($9E20–), and the calls to `put_str` point there. Some lines also get a new column. The original text stays in the ROM
- The frames of the "Level Complete" and "Bunny Didn't Make it" boxes are drawn right after the text, so the text keeps its original length (padded with spaces)
- Title screen: the nametable (RLE) is unpacked, 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added on row 25, and it is packed with RLE again and placed in free space in the fixed bank ($E200–)
- The bar at the bottom during play: the numbers in the instructions that place picture tiles one by one (`lda #`) are changed, so that it reads 「はやさ:」 (Speed:) and 「ほうせき:」 (Gems:)
- The kana glyphs are drawn into empty CHR tiles that no screen uses (in both halves, which the game switches between to animate)

Kept in the original language: the title "Fluffy Space Escape", "A Ludum Dare 40 Game", "Paused / Continue / Reset" in the pause menu (easy English), the build date and number on the ending screen, and "Ludum Dare 40" (the name of the event).

## Translated text

| Original | Japanese |
|---|---|
| The year is 2248. | ときは 2248ねん。 |
| You are a rabbit, and | あなたは うさぎ です。 |
| have been transported | テレポーターの こしょうで |
| into space after a | うちゅうに とばされて |
| teleporter mishap. | しまいました。 |
| You must fight your | うちゅうを すすんで |
| way through space to | いえに かえりましょう。 |
| make your way home. | (blank line) |
| You can use gems to | ほうせきを つかうと |
| activate teleporters, | テレポーターが うごきます。 |
| but beware; they are | でも ほうせきは おもい! |
| heavy! If you carry | たくさん もつと |
| too many, you will | うごくのが とても |
| slow down a lot! | おそく なって しまいます! |
| Good luck! | がんばって! |
| Level Complete! | ステージ クリア! |
| Bunny Didn't / Make it... | うさぎは ぶじに / かえれなかった... |
| Congratulations! | おめでとう! |
| Our hero was able to / return home safely / thanks to your / quick thinking! | きみの おかげで / うさぎは ぶじに / いえに かえれました! |
| Your quest is now / over. | これで ぼうけんは / おしまい です。 |
| - Stats - | - きろく - |
| Deaths: NONE! / Deaths: | ミス: なし! / ミス: |
| Made in 48 hours / for Ludum Dare 40 | Ludum Dare 40 の ために / 48じかんで つくりました |
| Thanks for playing! | あそんで くれて ありがとう! |
| Speed: | はやさ: |
| Gems: | ほうせき: |
| (added line) | にほんごばん (ひこうしき) |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
