# Through Dimensions — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES action puzzle game **Through Dimensions** with Japanese kana text added.

- Original game: **Through Dimensions**, by **IGW Games (Sarah Parker)** (made for Ludum Dare 48)
  - Source: https://github.com/potatolain/through-dimensions
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- On 2026-12-10 the author sent us a ROM with the author credit inside the game corrected. This Japanese version is made from that new ROM.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/throughdim_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478](https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478) (the version we used, 2026-12-09)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/through-dimensions original
    git -C original checkout 791489f0181d4309be1f5d68d4c41377b3292478

The original ROM (md5 `9f4f86de1ed667da37a108f791f29a5f`) is not in that source. Save the one from the author's page or release as `original/throughdim.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `791489f`, "Fixing attribution", unmodified). Its license is `original/LICENSE` |
| `original/throughdim.nes` (not here) | The original ROM (sent to us by the author; the same as the one used on 8BIT-HUB) |
| `ja/throughdim_ja.nes` | The Japanese ROM |
| [`ja/throughdim_ja.py`](ja/throughdim_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/throughdim_ja.py ja/throughdim_ja.nes
```

Only the text of the original ROM (`original/throughdim.nes`, md5 `9f4f86de1ed667da37a108f791f29a5f`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `0c25e57521205fc8dc06368c89ac97f3`.

- For the screens (title, story, text between levels, ending, credits), the text in the original source's `graphics/*.nam` files is changed, and they are compressed again in the same format (neslib RLE) and put back in their original place
- The kana glyphs go into empty tiles ($60–) of the CHR banks those screens use (0 and $A)
- "- Paused -" is text inside the program, so it is rewritten as kana tiles at the same length
- Adding 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") makes the title screen data 16 bytes longer, so it goes into free space in the fixed bank ($F870–), and the 2 bytes that point to it are updated
- The "deeper into the rifts" screen also goes into free space, and its 2 bytes in the table of between-level screens are updated. When the original game moves to the clear screen, its sound driver reads this screen's data as sound data, so the original bytes are left in place to keep the sound the same
- "Gems" and "Layer" at the top of the screen are now 「ほうせき」 and 「レイヤー」. The two words share the "e" tile ($EE), so only the second letter of "Gems" is moved to the unused tile $EA (one byte: `lda #$EE` → `lda #$EA`), and the glyphs are replaced in the 29 CHR banks used during play

Kept in the original language: the title "Through Dimensions", the author credits "@IGW Games" and "2021 @IGWGames", "Made for Ludum Dare 48", and "For Ludum Dare 48".

## Translated text

| Original | Japanese |
|---|---|
| - Press Start - | - スタートで はじめる - |
| (added line) | にほんごばん (ひこうしき) |
| Story | おはなし |
| One day, while tending to your garden, you notice an odd cloud. "What's this?" you ponder, unaware it might change your life. | あるひ にわの ていれを して いると ふしぎな くもが ありました。「なんだろう?」 この くもが じんせいを かえるとは しりません でした。 |
| Controls / Control Pad / Start / A Button | そうさ / じゅうじキー / スタート / A ボタン |
| Move / Pause / Interact | うごく / ポーズ / しらべる |
| - Paused - | - ポーズちゅう - |
| What Just happened? And what was that mysterious cloud? | いま なにが おきたの? それに あの ふしぎな くもは なんだろう? |
| What are these gems? They feel important. I think I might need them all later! | この ほうせきは なに? だいじな もの みたい。あとで ぜんぶ ひつように なる きが する! |
| Am I travelling through time? Or space? Something else? | じかんを たびして いるの? それとも くうかん? ほかの なにか? |
| I seem to be falling deeper and deeper into these rifts. I just want to go home. | どんどん ふかい さけめに おちて いく みたい。もう いえに かえりたい。 |
| As I travel deeper into the rifts, I start to wonder: Where will this end? | さけめの おくへ すすむ うちに ふと おもう。これは どこで おわるの だろう? |
| I feel like I've been here before. It must have been a nightmare. | まえにも ここに きた きが する。きっと わるい ゆめ だったんだ。 |
| You made it home safely! | ぶじに いえに かえれました! |
| You see your home, and everything is just as you remember it. | いえが みえます。なにもかも おぼえて いる とおりです。 |
| You may never know what happened, but that's ok. | なにが おきたのかは わからない ままでも いい。 |
| You are safe. | もう あんしん です。 |
| You Win | クリア |
| Made in 48 hours by | 48 じかんで つくった ひと |
| Thanks for playing! | あそんで くれて ありがとう! |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
