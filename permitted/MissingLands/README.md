# Missing Lands — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of **Missing Lands**, an NES game where a tiny frog gathers the pieces of a shattered world, with Japanese kana text added.

- Original game: **Missing Lands**, by **IGW Games (Sarah Parker)** (made in 48 hours for Ludum Dare 38)
  - Source: https://github.com/potatolain/missing-lands
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/missinglands_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87](https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87) (the version we used, 2024-01-26)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/missing-lands original
    git -C original checkout f6394cec82c3d3f7fdd9fc141ed7f029efd6df87

The original ROM (md5 `ea9600ffee6fec0a635d66975d296023`) is not in that source. Save the one from the author's page or release as `original/missinglands.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `f6394ce`, unmodified) |
| `original/missinglands.nes` (not here) | The original ROM (the one used on 8BIT-HUB) |
| `ja/missinglands_ja.nes` | The Japanese ROM |
| [`ja/missinglands_ja.py`](ja/missinglands_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/missinglands_ja.py ja/missinglands_ja.nes
```

Only the text of the original ROM (`original/missinglands.nes`, md5 `ea9600ffee6fec0a635d66975d296023`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `cde8194f770342a27a642bbb77cbbfc7` (the same every time you build it).

- All screen text is written with `put_str`. The strings sit together at $8003–$8287 in bank 0, so this area is repacked with the Japanese strings and the addresses in the calls to `put_str` are updated. For centred lines, the position on the screen is changed too
- The kana glyphs go into empty tiles ($60–) of CHR bank 0, which the title and text screens use. Letters, digits and symbols stay in the original font
- "Health:" and "World Chunks:" at the bottom of the play screen are written one tile number at a time by the code, so those numbers are changed to kana tiles. The kana go into empty tiles of CHR bank 2 that no level map uses
- 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") appears under the title on the title screen (row 9). It reuses the call that wrote the last line of the build information, "Commit counter: 45", so that line is no longer shown

Kept in the original language: the title "- Missing Lands -", "GAME OVER!", and the build information ("Built: ...", "Build #44 (...)").

## Translated text

| Original | Japanese |
|---|---|
| - Press Start - | - スタートで はじめる - |
| Ludum Dare 38 Entry | Ludum Dare 38 の さくひん |
| Commit counter: 45 | にほんごばん (ひこうしき) |
| You are a tiny frog trapped | きみは ちいさな せかいに |
| in a tiny world. | とじこめられた ちいさな カエル。 |
| You remember a time where | むかしは せかいが とても |
| your world was vast. | ひろかった ことを おぼえて いる。 |
| The pieces of that world | その せかいの かけらが |
| are scattered around you. | まわりに ちらばって いる。 |
| Can you restore this world | せかいを もとの すがたに |
| to its former glory? | もどせる かな? |
| Your quest has ended | きみの たびは おわった。 |
| Would you like to give | もう いちど |
|    it another try? | やって みる? |
| Level Complete! | ステージ クリア! |
| Congratulations! | おめでとう! |
| You have completed Missing | ぜんぶの ステージを |
| Worlds! | クリア しました! |
| By your diligence, the pieces | きみが がんばった おかげで |
| of your tiny world have come | ちいさな せかいの かけらが |
| back together. | ひとつに もどりました。 |
| Your journey is now over. | これで たびは おしまい です。 |
| Thanks for playing! | あそんで くれて ありがとう! |
| - Paused - | - ポーズちゅう - |
| Health: | たいりょく: |
| World Chunks: | せかいの かけら: |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
