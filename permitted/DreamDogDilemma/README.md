# Dream Dog Dilemma — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of **Dream Dog Dilemma**, an NES game about getting out of a strange dream world, with Japanese kana text added.

- Original game: **Dream Dog Dilemma**, by **IGW Games (Sarah Parker)** (made for Ludum Dare 49)
  - Source: https://github.com/potatolain/dream-dog-dilemma
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/dreamdog_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717](https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717) (the version we used, 2025-08-06)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/dream-dog-dilemma original
    git -C original checkout e573a6544895084fb48811733731361f2fa76717

The original ROM (md5 `023acd1323f8dfa0fd753b2a76d507b6`) is not in that source. Save the one from the author's page or release as `original/dreamdog.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `e573a65`, unmodified) |
| `original/dreamdog.nes` (not here) | The original ROM (the one used on 8BIT-HUB, md5 `023acd1323f8dfa0fd753b2a76d507b6`) |
| `ja/dreamdog_ja.nes` | The Japanese ROM (md5 `cbb71ad3ef9eb24106b6687e702a7048`) |
| [`ja/dreamdog_ja.py`](ja/dreamdog_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/dreamdog_ja.py ja/dreamdog_ja.nes
```

Only the text of the original ROM is rewritten. The gameplay is unchanged. The result is byte-for-byte the same every time you build it.

- All text is shown with the tiles of CHR bank 0 (for menus). The kana glyphs (87 characters) go into tiles of this bank that the title picture does not use (part of $60–$DF). $E0–$FF are left alone (frames, and tiles that the "corrupted text" effect can show)
- For the dialog (18 conversations) and the `put_str` text, the tile number is the character code minus $20, so they are written in the same place at the same length or shorter. A page of dialog is 3 lines of 30 characters, and the number of pages is the same as the original
- The story, epilepsy warning and ending screens are RLE nametables. They are unpacked, rewritten, and packed again to no more than their original size
- The title screen gains one line, 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)"), and no longer fits in its original place. It goes into free space at the end of the fixed bank ($F710–, the zero fill after DATA and before DMC), and the one address in `vram_unrle(title)` points there

Kept in the original language: the logo (Dream Dog Dilemma), "Made for Ludum Dare 49", the staff roll (names of people and tools), "- Paused -" (easy English), "Layer 1" in the in-game HUD (it is drawn with picture tiles found in every terrain bank), the error screen (not normally shown), and the unused corrupted text (`corruptionText`).

## Translated text (main lines)

| Original | Japanese |
|---|---|
| - Press Start - | - スタートで はじめる - |
| (added line) | にほんごばん (ひこうしき) |
| Story / Controls | おはなし / そうさ |
| Control Pad — Move / A Button — Interact | じゅうじキー — うごく / A ボタン — しらべる |
| "It's a simple experiment, wear this for 2 minutes. ..." | 「かんたんな じっけん だよ。 これを 2ふん つけて いて。 ...」 |
| Epilepsy Warning | ひかりの ちゅうい |
| You blacked out! | きを うしなった! |
| You find yourself awake in a familiar place / That must have been a nightmare | きが つくと みおぼえの ばしょに いた。 / あれは わるい ゆめ だったんだ。 |
| Continue / Restore last checkpoint | つづける / まえの ちてんから やりなおす |
| The puppy led you through a nearby door ... | こいぬに ついて いくと ちかくの ドアの さきに ... |
| Deaths: | やられた: |
| Hello! Be careful out there; this world is dangerous. | こんにちは! きを つけてね。 この せかいは きけん だよ。 |
| Hello! How did you get here? | こんにちは! どうやって ここに きたの? |
| There are doors like these all over. ... | こういう ドアが あちこちに あるよ。 ... |
| The radio nearby seems very strange. ... | ちかくの ラジオが とても へん なんだ。 ... |
| Sometimes I feel like I am trapped in a huge computer. | ときどき でっかい けいさんきの なかに いる きが するよ。 |
| Never trust a doctor that promises you your own oasis. | じぶんだけの オアシスを くれる はかせは しんじちゃ だめだよ。 |
| This is MY castle! ALL MINE! | ここは ぼくの おしろ! ぜんぶ ぼくの もの! |
| There is a puppy in that building!!!! | あの たてものに こいぬが いるよ!!!! |

All the other dialog is translated too (the full text is in [`ja/dreamdog_ja.py`](ja/dreamdog_ja.py)).
The wordplay (desert / dessert, FoE / foes, break) cannot be translated as it is, so those lines were rewritten to make sense in Japanese.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
