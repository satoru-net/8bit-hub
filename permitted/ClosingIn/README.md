# Closing In: Barney's Daring Escape — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES action game **Closing In: Barney's Daring Escape** with Japanese kana text added.

- Original game: **Closing In: Barney's Daring Escape**, by **IGW Games (Sarah Parker)** (made in 48 hours for Ludum Dare 42)
  - Source: https://github.com/potatolain/daring-escape
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/daringescape_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d](https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d) (the version we used, 2024-01-26)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/daring-escape original
    git -C original checkout 88efb873cd6bc2e6d8f8dea8a100576e7c3a232d

The original ROM (md5 `db66ba50a468adca8955ec41555c81c2`) is not in that source. Save the one from the author's page or release as `original/daringescape.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `88efb87`, unmodified) |
| `original/daringescape.nes` (not here) | The original ROM (the one used on 8BIT-HUB) |
| `ja/daringescape_ja.nes` | The Japanese ROM |
| [`ja/daringescape_ja.py`](ja/daringescape_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/daringescape_ja.py ja/daringescape_ja.nes
```

Only the text of the original ROM (`original/daringescape.nes`, md5 `db66ba50a468adca8955ec41555c81c2`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `e6599a597498d2b491fb41bede745133`.

- In this game, the tile number is the character code minus 0x20. Kana are drawn into the empty tiles $60–$DF of the menu graphics (CHR bank 0) and written as character codes $80–$FF
- Strings are overwritten in their original place. The one that does not fit (「いいえ」, "No") goes into free space in PRG bank 2 ($BE20–), and the address in the calling code is updated
- A page of dialog is 3 lines of 30 characters. All of it fits in the original length
- Title screen: after the `put_str` that writes "Press Start", a small routine (in free space in bank 2) calls `put_str` once more to write 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)")

Kept in the original language: the title (Closing In! / Barney's Daring Escape), "Copyright 2018 @igwgames", "Made in 48hrs for #LDJAM 42", Game Over, the names of people and tools in the credits, the URLs, "- NES Starter Kit -", and the developer error screen that only appears when something breaks.

## Translated text

| Original | Japanese |
|---|---|
| Press Start | スタートで はじめる |
| - Paused - | - ポーズちゅう - |
| Continue? | つづける? |
| Yes | はい |
| No | いいえ |
| Daydream | ゆめ |
| Barney realized he had | バーニーは たびの とちゅうで |
| dreampt about dying at | やられて しまう ゆめを |
| this point in his  | みて いた ことに |
| journey... | きづいた... |
| He wakes to find the | めを さますと せかいは |
| world still shrinking, | まだ ちぢみ つづけ、 |
| and his health | からだも よわって |
| deteriorating. | いた。 |
| RUN, BARNEY!! | にげろ、バーニー!! |
| - Congratulations - | - おめでとう - |
| With your help, Barney | きみの おかげで バーニーは |
| was able to find his way | あんぜんな じげんに |
| to a safe dimension. | たどりつけた。 |
| Since you found enough | ぶひんが たくさん あつまったので |
| vacuum pieces, the | この じげんの かがくしゃが |
| the scientists in this | こわれた せかいを |
| dimension were able to | もとに もどせた。 |
| reverse the damage. |  |
| Barney is headed back | バーニーは いえに |
| home. | かえる ところだ。 |
| The scientists in this | この じげんの かがくしゃは |
| dimension were able to | こわれるのを とめられたが、 |
| stop the damage, though | もとには もどせなかった。 |
| they could not reverse |  |
| it. |  |
| Barney has been | バーニーは かがくしゃたちと |
| welcomed to stay with | この じげんで くらす |
| the scientists in their | ことに なった。 |
| dimension. |  |
| - Credits - | - クレジット - |
| Game Design and Logic | ゲームデザイン・プログラム |
| Created using: | つかった どうぐ: |
| NES Starter Kit is a free | NES Starter Kit は ファミコンの |
| game + guide for making | ゲームの つくりかたを まなべる |
| Nintendo Games. | むりょうの ゲームと ガイド。 |
| If I could make this in | 48 じかんで これが つくれた。 |
| 48 hours, what could | きみなら なにが |
| you do? | つくれるかな? |
| Thanks for | あそんで くれて |
|  Playing! | ありがとう! |
| Welcome to nes… | nes-starter-kit へ ようこそ! |
| Hello! How… | こんにちは! げんき? / ...まって、なんで にげないの!? せかいが おわろうと してるよ! / せかいが なぞの ちからに のみこまれて いるんだ。 / すむ ばしょが なくなって いく! どこかに にげみちが ある はず! / わし? もう はしれないよ。 いいんだ。 いい じんせい だった... / いけ! まだ まにあう うちに! |
| It never ends… | きりが ない! なんにちも くらやみから にげて きた。 / 20 の じげんを とおりぬけた のに まだ おわりが みえない! / もう はしれない。 くらやみが あしの いたみを けして くれると いいな... |
| The thing next… | となりに あるのは ハートだよ。 たいりょくが すこし もどる。 とって いきな! |
| Grab the key… | みなみに ある カギを とって! やくに たつ かも... |
| The weird thing… | となりの へんな ものは、 くうかんを ととのえる きかいの ぶひんだよ。 / くみたてる ことが できれば、 ぜんぶ もとに もどせる かもしれない... / でも しってる ぶひんは これだけ。 ちいさな さけめを なおすにも たくさん いるんだ。 / まだ にげるなら、これを あつめて おくと いい。 / だれかが つかって、なんとか して くれるかも! |
| Some creatures… | せかいが ちぢむのを みて、 おかしく なった いきものが いるんだ... / あいつらは おそって くるよ。 よけないと やられるよ! / なぜか わしは へいき だけど、 たびびとが たくさん やられるのを みた。 / きを つけて! |
| RUN!!!!… | にげろ!!!! |
| The darkness… | くらやみが もっと はやく せまって きた。 いそいで! |
| I've heard… | この さきに かがくしゃの けんきゅうじょが あるらしい。 ロボットと いきものを / あわせて いるって うわさだ。 / じかんと くうかんを あやつれる とも いわれてる。 / くらやみを とめられる かもしれない。 / でも つくった ものは らんぼうらしい。 きを つけて! |
| Hey, you put… | べつの がめんに うつされた! すごい! |
| Our lab is… | けんきゅうじょは このさき! にげろ! |
| Oh my goodness… | まあ たいへん、だいじょうぶ!? その みちから きた ひとは なんびゃくねんも いなかったわ。 / あそこには しっぱいした ロボットを おいて いるの。 ずっと むかし だれかが / まちがえて、おとなしい はたらく ロボットが とても らんぼうに なったの。 / あなたの せかいが きえて、 すむ ばしょが なくなって いるのね? / それなら たすけられるわ。 なんじゅうねんか まえに おなじ ことが あって、とめかたを みつけたの。 / くうかんを ととのえる きかいの ぶひんを 12 こも もってるのね。 / それを くれれば、もとに もどして あなたは いえに かえれるわ。 / したの とびらから じぶんの じげんに かえれるわ。 |
| Oh my goodness… | まあ たいへん、だいじょうぶ!? その みちから きた ひとは なんびゃくねんも いなかったわ。 / あそこには しっぱいした ロボットを おいて いるの。 ずっと むかし だれかが / まちがえて、おとなしい はたらく ロボットが とても らんぼうに なったの。 / あなたの せかいが きえて、 すむ ばしょが なくなって いるのね? / ざんねん だけど、あまり できる ことが ないの。 まえにも あった けれど... / なおすには きかいの ぶひんが いるけど、この じげんには もう ないの。 / ここで くらしても いいのよ。 うしろの とびらの さきが わたしたちの すむ ところ。 / たべものも ばしょも たっぷり あるわ。 ほんとうに おきのどくに... |
| Barney moved… | バーニーは つぎの じげんへ すすんだ... |
| (added line) | にほんごばん (ひこうしき) |

Where the Original column ends in "…", only the beginning of the English dialog is shown. " / " marks a new page.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
