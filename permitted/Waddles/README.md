# Waddles the Duck — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

A version of the NES action game **Waddles the Duck** with Japanese kana text added.

- Original game: **Waddles the Duck**, by **IGW Games (Sarah Parker)**
  - Source: https://github.com/potatolain/waddles-the-duck
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This Japanese version was made with permission to translate from the author (by email, 2026-12-10). It is an unofficial translation and is not affiliated with the original author.
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/waddles_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c](https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c) (the version we used, 2025-08-06)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/waddles-the-duck original
    git -C original checkout e093e4980058970444d6661cb3fec8bc4ecd7d4c

The original ROM (md5 `055b4c234f2a96273e015a815d6aa9cd`) is not in that source. Save the one from the author's page or release as `original/waddles.nes`.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `e093e49`, unmodified). Its license is `original/LICENSE` |
| `original/waddles.nes` (not here) | The original ROM (the one used on 8BIT-HUB) |
| `ja/waddles_ja.nes` | The Japanese ROM |
| [`ja/waddles_ja.py`](ja/waddles_ja.py) | Script that makes the Japanese version from the original ROM |
| [`ja/kana8.json`](ja/kana8.json) | Kana glyphs (8×8). Kana and symbols are from Misaki Gothic 2nd by Num Kadoma |

## How to build

```
python3 ja/waddles_ja.py ja/waddles_ja.nes
```

Only the text of the original ROM (`original/waddles.nes`, md5 `055b4c234f2a96273e015a815d6aa9cd`) is rewritten. The gameplay is unchanged.
The md5 of the resulting ROM is `98b1de2974c0a84739187b56d8547405` (the same every time you build it).

- The story screens (the intro and the two endings) are nametables (PackBits). Their text rows are rewritten and packed back into the same place
- A line 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") is added to the title screen (the nametable moves to free space in the fixed bank)
- This game's CHR is RAM, so the kana glyphs are stored in free space in the ROM, and small added routines copy them to VRAM while the screen is off
  - For menus (92 characters): after `load_menu` for the intro, title and endings (the "READY!" screen is unchanged)
  - For play (57 characters, the talk with the professor): after `load_graphics_data`, into tiles $80–$BF, which are never shown during play
  - No RAM is used
- The professor's dialog is replaced in place at the same length

Kept in the original language: the logo, "Copyright 2016-2017", the credits (names and the list of tools), and READY!, GEMS, LEVEL, PRESS START and PAUSE, which are easy English.

## Translated text

| Scene | Original (English) | Japanese |
|---|---|---|
| Intro 1 | One day, a duck named waddles was out in the pond with his family. his son's birthday had just passed, and they were about to go to the humans for bread. then, suddenly, disaster struck. in a bright flash of light, everything disappeared! | あるひ、ワドルズ という アヒルは かぞくと いけに いました。 むすこの たんじょうびが すぎた ばかりで、みんなで にんげんに パンを もらいに いく ところ でした。 そのとき とつぜん、たいへんな ことが おきました。 ぴかっと ひかりが はしって、 なにもかも きえて しまったのです! |
| Intro 2 | Worriedly, waddles left the pond. he asked the first duck he saw for help. "excuse me, but have you seen my wife or kids?" he asked. "howard, you don't have any kids. you've been floating in the pond alone all day. i'm getting worried." | しんぱいに なった ワドルズは いけを でて、さいしょに あった アヒルに たすけを もとめました。 「すみません、わたしの つまや こどもを みませんでしたか?」 と ワドルズは たずねました。 「ハワード、きみに こどもは いないよ。きょうは いちにちじゅう ひとりで いけに ういて いたよ。 だいじょうぶかい?」 |
| Intro 3 | Now in a panic, waddles asked if the duck knew anyone that did time travel. "well, professor quack has been trying for years. he is always talking about how yellow gems could take you anywhere," the duck replied. waddles thanked the duck, and set off without another word. | あわてた ワドルズは、じかんを たびする ひとを しらないか アヒルに たずねました。 「そうだなあ、クワック はかせが なんねんも ためして いるよ。 きいろい ほうせきが あれば どこへでも いけると いつも はなして いる。」と アヒルは こたえました。 ワドルズは おれいを いうと、 すぐに でかけました。 |
| Ending A (normal) 1 | After stepping on the teleporter, waddles opened his eyes to a very familiar lake. "dad!?" two older ducks exclaimed, running to greet him at full speed. "we thought we'd never see you again!" they yelled. | テレポーターに のった ワドルズが めを あけると、そこは よく しって いる みずうみでした。 「パパ!?」 おとなに なった 2わの アヒルが さけんで、いちもくさんに かけよって きました。 「もう あえないと おもってた!」 と ふたりは さけびました。 |
| Ending A (normal) 2 | "you two have grown up a lot. i'm proud to see you both." said waddles. "is your mother around?" he asked. "she passed away last year, dad. i'm sorry," his son somberly stated. | 「ふたりとも おおきく なったね。 りっぱに なって うれしいよ。」 と ワドルズは いいました。 「ママは いるかい?」と かれは たずねました。 「ママは きょねん なくなったんだ。 ごめんね、パパ。」と むすこが しずかに こたえました。 |
| Ending A (normal) 3 | "where is donald? how is he doing?" waddles followed up. after a brief silence, his daughter answered: "donald was hurt crossing the road a few weeks ago, dad... he didn't make it. i am so, so sorry." | 「ドナルドは どこ? げんきに して いるかい?」と ワドルズは つづけて たずねました。 すこし だまった あと、むすめが こたえました。「ドナルドは なんしゅうかんか まえに みちを わたって いて けがを したの。 パパ... たすからなかったの。 ほんとうに ごめんなさい。」 |
| Ending A (normal) 4 | "so what happened to you, anyway?" she continued. "you just kind of disappeared..." "if i'm honest, i don't know." waddles replied. "i am just so glad to see you both again. i will be here for you as long as i can." he finished. | 「それで パパは どう したの? きゅうに いなく なって。」 と むすめは つづけました。 「しょうじき いうと、よく わからないんだ。」と ワドルズ。 「また ふたりに あえて ほんとうに うれしいよ。これからは できる かぎり、ずっと そばに いるよ。」 と かれは いいました。 |
| Ending A (normal) 5 | Waddles often wondered if he could have done something differently to make things better. perhaps if he spent more time, or found more gems... still, waddles and his family lived a happy life together, quickly making up for lost time. thus ends the story of waddles the duck. | ワドルズは ときどき おもいました。 もっと じかんを かけるか、 ほうせきを もっと あつめて いたら もっと よく なったのでは ないか と。 それでも ワドルズと かぞくは しあわせに くらし、なくした じかんを すぐに とりもどしました。 こうして アヒルの ワドルズの おはなしは おしまい です。 |
| Ending B (true) 1 | As soon as waddles hit the water, his vision faded to black. he tried to open his eyes but nothing happened. then, there was silence. a long, eerie silence... | ワドルズが みずに ふれた とたん、 めの まえが まっくらに なりました。 めを あけようと しても、 なにも おきません。 それから しずかに なりました。 ながい、ぶきみな しずけさ でした。 |
| Ending B (true) 2 | Then came the screaming. his wife and children faded in. "... are you okay?" "you were hit by lightning!" "can you hear us!?" waddles felt a smile form on his face as his sight returned. | やがて さけびごえが きこえて、 つまと こどもたちが みえて きました。 「だいじょうぶ? かみなりに うたれたのよ! きこえる!?」 めが みえる ように なると、 ワドルズの かおに えがおが うかびました。 |
| Ending B (true) 3 | It felt like a miracle. not five minutes could have passed since his departure. once he found the energy to speak, he said, "i am okay. i am here." a look of relief formed across everyone's faces. | まるで きせきの ようでした。 でかけてから まだ 5ふんも たって いなかったのです。 ちからを ふりしぼって、かれは いいました。「だいじょうぶ。 ここに いるよ。」 みんなの かおに ほっと した ようすが うかびました。 |
| Ending B (true) 4 | His daughter spoke next, asking: "why are you smiling?" waddles paused for a moment before answering: "i thought i was a goner. i am just so glad to see you all again, and to still be here." | つぎに むすめが ききました。 「どうして わらって いるの?」 ワドルズは すこし だまってから こたえました。「もう だめかと おもったんだ。また みんなに あえて、まだ ここに いられて ほんとうに うれしいんだよ。」 |
| Ending B (true) 5 | Waddles and his family went on to live full, happy lives. he never told anyone about what happened. over time, he found himself wondering if it had ever happened at all. this didn't truly matter to waddles. he knew he got a second chance, and that was all that mattered to him. | ワドルズと かぞくは その あと しあわせに くらしました。 かれは この ことを だれにも はなしませんでした。そのうち、 ほんとうに あった ことなのか わからなく なって きました。 でも それは どうでも よかった のです。ワドルズは 2どめの チャンスを もらいました。それが かれに とって すべて でした。 |
| Credits 2 (last line) | Thanks for playing! | あそんで くれて ありがとう! |
| Talk with the professor | Waddles, you've made it! This teleporter can send you back in time. | ワドルズ、よく きたね! この そうちで むかしに もどる ことが できるよ。 |
| Talk with the professor | It isn't the most precise, but it will get you close to your own time. | とても せいかく とは いえないが、 きみの じだいの ちかくまでは いける はずだ。 |
| Talk with the professor | Close to my own time? | わたしの じだいの ちかく? |
| Talk with the professor | Yes. It should have a margin of error around... 50 years. | そうだ。ずれは だいたい... 50ねん くらいかな。 |
| Talk with the professor | Is that as close as you can get? | それより ちかくは むり なの? |
| Talk with the professor | With more time and gems, I could get closer, but it would take years. | もっと じかんと ほうせきが あれば もっと ちかく できるが、 なんねんも かかって しまう。 |
| Talk with the professor | Are you ready? | じゅんびは いいかね? |
| Talk with the professor | Waddles, you've made it! | ワドルズ、よく きたね! |
| Talk with the professor | The panel upstairs can take you to the exact date and time you were taken from. | うえの きかいを つかえば、 きみが つれて いかれた その ひ、 その じかんに もどれるんだ。 |
| Talk with the professor | That's amazing! | すごい! |
| Talk with the professor | There is a catch, however... | ただし、ひとつ もんだいが ある... |
| Talk with the professor | When you go through, you will lose your ability to travel through dimensions. | そこを とおると、せかいを いどうする ちからが なくなる。 |
| Talk with the professor | The world around you may go a bit crazy. | まわりの せかいが すこし おかしく なるかも しれない。 |
| Talk with the professor | Try to get back to the place in time you came from, even if the path is unfamiliar. | みちが しらない ものに なって いても、きみが いた ときと ばしょへ もどるんだ。 |
| Talk with the professor | When you find it, you will be transported back to your own timeline. | そこに つけば、もとの じかんへ かえれる。 |
| Talk with the professor | So I can see my family again? | また みんなに あえるの? |
| Talk with the professor | Luck willing, yes. | うまく いけば、きっと。 |
| Talk with the professor | That is all I need to hear. | それが きければ いいんだ。 |
| Talk with the professor | I am ready. | じゅんびは できたよ。 |
| Talk with the professor | Good luck, Waddles. | がんばれ、ワドルズ。 |
| Title screen | (added line) | にほんごばん (ひこうしき) |
| Names in dialog | Prof / Waddles | はかせ / ワドルズ |

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
The kana glyphs follow the terms of the Misaki font (by Num Kadoma, https://littlelimit.net/misaki.htm).
