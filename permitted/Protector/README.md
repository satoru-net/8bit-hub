# Protector — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES shooter **Protector** with Japanese kana text added.

- Original game: **Protector**, by **Khopa** (Ludum Dare 46, 2020)
  - Source: https://github.com/Khopa/protector_ldjam46
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-11). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/protector_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/Khopa/protector_ldjam46/tree/983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7](https://github.com/Khopa/protector_ldjam46/tree/983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7) (the version we used, 2020-04-26)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/Khopa/protector_ldjam46 original
    git -C original checkout 983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7

The original ROM is `protector.nes` in that source (md5 `12b27f817bdf937f79b662f14e048192`).

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source and ROM (commit `983d6ce`) |
| `ja/protector_ja.nes` | The Japanese ROM |
| [`ja/protector_ja.py`](ja/protector_ja.py) | Script that makes the Japanese version from the original ROM. How it works is explained at the top of the file |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/protector_ja.py ja/protector_ja.nes
```

Only the text (strings, text screens and unused background tiles) is rewritten. The gameplay is unchanged. The md5 of the resulting ROM is `be4a239dc0da7ed4fa3ba0eb5c13be98`.

Kept in the original language: the title logo, "#LDJAM 46 ENTRY" and "BY KHOPA".

## Translated text

| Original | Japanese |
|---|---|
| PRESS START | スタートで はじめる |
| DOCTOR: | ドクター: |
| THESE ARE DARK TIMES | いまは くらい じだいだ。 |
| THE WORLD IS UNDER ATTACK | せかいが おそわれて いる。 |
| AN INVISIBLE ENEMY IS HERE | めに みえない てきが きた。 |
| THAT YOU ONLY CAN SEE | みえるのは きみ だけだ。 |
| THE VIRUS... | その てきは ウイルス... |
| PROTECT THE NURSES | かんごしさんを まもって くれ。 |
| WITH YOUR ANTIVIRUS GUN | ウイルスを たおす じゅうで。 |
| YOU ARE OUR ONLY HOPE | きみ だけが たよりだ。 |
| GO AND ERADICATE THEM | さあ、やっつけに いこう! |
| START PAUSE | スタート いちじ ていし |
| SEL TOGGLE ♪ | セレクト おんがく ♪ オン オフ |
| A HOLD TO STRAFE | A おしながら うごくと むきは そのまま |
| B FIRE / MOVE | B うつ / うごく |
| YOU | きみ |
| NURSE TO KEEP ALIVE | かんごしさん まもって あげよう |
| VIRUS TO DESTROY | ウイルス やっつけよう |
| GAME OVER / SCORE: | ゲーム オーバー / スコア: |
| (added line) | にほんごばん (ひこうしき) |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
