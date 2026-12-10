# Depths — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES game **Depths** with Japanese kana text added.

- Original game: **Depths**, by **Sarah Parker** (IGW Games)
  - Game site: https://depths.nes.science
  - Source: https://github.com/potatolain/depths (branch `release`, commit `301b3be`)
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- **Content note**: this game deals with suicide (passive suicidal ideation: the feeling of wanting to disappear). Like the original, it says so on its first screen.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/depths_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00](https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00) (the version we used, 2024-02-08)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/depths original
    git -C original checkout 301b3be4d9f681545907c0bae76916cde70afe00

The original ROM (md5 `22346d1c733dd6ce1ea53a992a7aaa37`) is not in that source. Save the one from the author's page or release as `original/depths.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on the `release` branch, `301b3be`, unmodified). Its license is `original/LICENSE` |
| `original/depths.nes` (not here) | The original ROM (`ld44.latest.nes`, the "Rom Download" on the game's site) |
| `ja/depths_ja.nes` | The Japanese ROM |
| [`ja/depths_ja.py`](ja/depths_ja.py) | Script that makes the Japanese version from the original ROM (all the translated text is in it) |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/depths_ja.py ja/depths_ja.nes
```

Only the text data and the graphics of the original ROM (`original/depths.nes`, md5 `22346d1c733dd6ce1ea53a992a7aaa37`, MMC1, 128K PRG / 128K CHR) are rewritten.
The only change to program code is 12 bytes of numbers (tile numbers) in the part that draws "Stamina" and "Preservers" at the top of the screen. The result is the same every time you build it (md5 `bf2a6d4d4bc1a572fe8c870200751867`).

- Kana are placed in the 78 tiles of the text graphics (CHR banks 7 and 8) that neither the title screen nor the final "Thank You" screen uses (77 of them are used)
- Dialog keeps the original box of 30 characters × 3 lines and the same number of pages, so you press A the same number of times. Text that does not fit goes into free space in the same bank (bank 4), and the pointer table (in the DATA image in the fixed bank) is updated
- Text screens (RLE) are unpacked, rewritten and packed again in the same format; all of them fit in their original size. The game-over "fates" move to free space in bank 2
- At game over, the original game initialises its sound driver while the dialog bank is still mapped, so it reads text bytes (at `$857A`) as song data. To keep the sound and RAM the same as the original, the bytes around there (bank 4 `$8540–$863F`) are left unchanged
- スタミナ (Stamina) and うきわ (Preservers) at the top: kana are placed in the blank tiles `$7C–$7F` and `$BC–$BE` of the in-game graphics (CHR banks 5 and 6), and the tile numbers in the HUD code (`draw_hud`, bank 2 `$84B7`, `$84C1`, `$84D9–$8506`) are changed to point at them. The original letter tiles are untouched. Why these tiles: the original game sometimes reads `$2007` while the screen is being drawn, and the graphics byte the PPU is pointing at then ends up in the sound state. The PPU never points at these tiles at that time, so sound and RAM stay the same as the original. Changing other in-game tiles made them drift in testing

Kept in the original language: the "Depths" logo and headings, the URL, the author's name and copyright, "- Paused -", the names of people and works (Anna Borges, Chloe Price, Final Fantasy 9 and so on), book titles, the names and numbers of the US crisis lines, and the debug error screen.

## Translated text (main lines)

| Original | Japanese |
|---|---|
| Peaceful Game / Normal Game | のんびり / ふつう |
| (added line) | にほんごばん (ひこうしき) |
| The world is silent, aside from the sound of breaking waves. … | せかいは しずかだ。きこえるのは くだける なみの おと だけ。… |
| Note / This game makes references to suicide. | ちゅうい / この ゲームには じさつに ふれる ないようが あります。 |
| I'm in the middle of the ocean / I have to stay afloat... | うみの まんなかに いる。/ うかんで いなくちゃ... |
| Huh? This live preserver has a small bottle of pills on it. | あれ? この うきわに、くすりの ちいさな びんが ついてる。 |
| Stay afloat, human! | しずまないでね、にんげんさん! |
| This driftwood has a pattern like a book on it... | この りゅうぼくには ほん みたいな もようが ある... |
| I found myself starting to drift to the bottom of the ocean... | わたしは うみの そこへ しずみかけて いた... |
| passing away in an unexpected accident (and 9 more) | おもいがけない じこで なくなる こと。(and 9 more) |
| But no, I can't give up this easily! | でも だめだ。こんなに かんたんに あきらめる もんか! |
| You find a raft in the middle of the ocean. … | うみの まんなかで いかだを みつけた。… |
| Game Design, Music + Art / Inspired by a post by | ゲームの せっけい,おんがく,え / もとに なった きじを かいた ひと |
| Read the article: / A few life preservers: / In case you need one. | きじを よむ: / いくつかの うきわ: / ひつような ときの ために。 |
| Thank You / For Playing! | あそんで くれて / ありがとう! |
| Stamina / Preservers (top of the screen) | スタミナ / うきわ |

The full text of the dialog (35 messages) and the screens (10) is in [`ja/depths_ja.py`](ja/depths_ja.py).

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
