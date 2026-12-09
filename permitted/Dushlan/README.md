# Dúshlán — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

The NES falling-block puzzle **Dúshlán**, translated into Japanese kana.

- Original game: **Dúshlán**, by **Peter McQuillan** (music and sound effects: Teuthida)
  - Source: https://github.com/soiaf/Dushlan
  - License chosen by the author for the original game: BSD 3-Clause License (`LICENSE`). The sound engine ggsound (by Derek Andrews) is under The Unlicense (`original/ggsound_UNLICENSE.txt`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-09). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/dushlan_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa](https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa) (the version we used, 2017-03-22)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/soiaf/Dushlan original
    git -C original checkout ff9f8646e3d968185942fe6c91bd7e9da574c7fa

The original ROM is `dushlan.nes` in that source (md5 `562731c16429c8948fe4b40072db1903`).

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `ff9f864`, unmodified). Its license is `original/license.txt` |
| `original/dushlan.nes` (not here) | The original ROM (it comes with the source) |
| `ja/dushlan_ja.nes` | The Japanese ROM |
| [`ja/dushlan_ja.py`](ja/dushlan_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/dushlan_ja.py ja/dushlan_ja.nes
```

Only the text of the original ROM (`original/dushlan.nes`, md5 `562731c16429c8948fe4b40072db1903`) is rewritten. The gameplay is unchanged.

- Text (menus, level names, descriptions and so on): kana tile numbers are written in the same place as the original (all of it is shorter than the original)
- SAVED, SCORE, GHOST, LINES, BOMBS and Off are picture tiles, so kana are redrawn into the same tiles. HIGH and NEXT are changed in the nametable
- The big YOU WIN made of blocks becomes 「ゲーム クリア!」 ("Game clear!") in kana drawn with blocks. The big GAME OVER stays in the original English. It is written right after the screen is turned off, and where the original logo was drawn the game waits the same number of frames (10), so the timing is the same as the original
- A small routine that writes 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") right after the title screen is turned off goes into free space at the end of PRG ($FE37–)
- The kana glyphs go into empty tiles of pattern table 0. Letters, digits and symbols use the original game's font

Kept in the original language: the author's logo (DÚSHLÁN), "(c)2016 Peter McQuillan", and the squid picture at the start (Music by Teuthida).

## Translated text

| Original | Japanese |
|---|---|
| Music and sounds by Teuthida | おんがく・こうかおん: Teuthida |
| Start Game | ゲーム スタート |
| Difficulty (Normal) / (Hard) | むずかしさ (ふつう) / (むずかしい) |
| Drop Method (Full) / (While Held) / (Mixture) | おとしかた (いっきに) / (おしている あいだ) / (りょうほう) |
| In Game Music (Theme A/B/C) / (Off) | ゲームの おんがく (きょく A/B/C) / (なし) |
| Controls (Down=Drop) / (Down=Spin) | そうさ (した=おとす) / (した=まわす) |
| LEVEL 01 | レベル 01 |
| HIGH | ハイスコア |
| SCORE | スコア |
| SAVED | キープ |
| NEXT | つぎ |
| GHOST On / Off | めじるし オン / オフ |
| LINES | ライン |
| BOMBS | ばくだん |
| LEFT | のこり |
| PAUSED | ポーズ |
| 1 - Nice and Easy | 1 - のんびり いこう |
| 2 - Spice it up | 2 - スパイスを ちょっと |
| 3 - G'day Mate | 3 - さかさまの せかい |
| 4 - Shooting Star | 4 - ながれぼし |
| 5 - More Stars | 5 - もっと ながれぼし |
| 6 - Tick Tock | 6 - チクタク |
| 7 - Countdown | 7 - カウントダウン |
| 8 - Sliding Floor | 8 - すべる ゆか |
| 9 - Mix it up | 9 - ごちゃまぜ |
| 10 - Rising Fall | 10 - のぼる ゆか |
| DEFUSE ALL THE BOMBS / BEFORE TIME RUNS OUT | じかんが なくなる まえに / ばくだんを ぜんぶ とめよう |
| REACH YOUR TARGET LINES / BEFORE YOUR PIECES RUN OUT | ブロックが なくなる まえに / きめられた かずの ラインを けそう |
| YOU WIN (block letters) | ゲーム クリア! (block letters) |
| CONGRATULATIONS | おめでとう! |
| NEW HIGH SCORE | あたらしい ハイスコア |
| (added line) | にほんごばん (ひこうしき) |

In level 3 the blocks fall upward ("G'day Mate" is an Australian greeting, from the other side of the Earth), so we called it 「さかさまの せかい」 ("Upside-down world").

## License

The original game is under the **BSD 3-Clause License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The sound engine ggsound is under The Unlicense. The author's name is not used to endorse or promote this translation.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).

Copyright (c) 2016 Peter McQuillan. All rights reserved. See `LICENSE` for the redistribution conditions and disclaimer.
