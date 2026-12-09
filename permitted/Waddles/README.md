# Waddles the Duck 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の アクションゲーム **Waddles the Duck** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Waddles the Duck** — 作者 **IGW Games (Sarah Parker)** さん
  - ソース: https://github.com/potatolain/waddles-the-duck
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c](https://github.com/potatolain/waddles-the-duck/tree/e093e4980058970444d6661cb3fec8bc4ecd7d4c) (日本語版などを 作る ときに 使った 版、2025-08-06)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/waddles-the-duck original
    git -C original checkout e093e4980058970444d6661cb3fec8bc4ecd7d4c

元の ROM (md5 `055b4c234f2a96273e015a815d6aa9cd`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/waddles.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `e093e49`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/waddles.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `e093e49` を そのまま)。ライセンスは `original/LICENSE` |
| `original/waddles.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/waddles_ja.nes` | 日本語版の ROM |
| `ja/waddles_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/waddles_ja.py ja/waddles_ja.nes
```

元の ROM (`original/waddles.nes`、md5 `055b4c234f2a96273e015a815d6aa9cd`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `98b1de2974c0a84739187b56d8547405` です (なんど 作っても 同じ)。

- 話の 画面 (はじめの 話・2 とおりの おわり) は 名前表 (PackBits) の 文字の 行を 書きかえて、元と 同じ 場所に 詰めなおす
- 題の 画面に 「にほんごばん (ひこうしき)」の 行を 足す (名前表を 固定バンクの 空きに 置きなおす)
- この ゲームの CHR は RAM なので、かなの 字形は ROM の 空きに 置き、画面を 止めて いる あいだに VRAM へ 写す 小さな 手続きを 足す
  - メニュー用 (92 字): はじめの 話・題・おわりの load_menu の あと (「READY!」の 画面は 元の まま)
  - ゲーム中用 (57 字、はかせとの 会話): load_graphics_data の あと、ゲーム中は 出ない タイル $80〜$BF へ
  - RAM は 使いません

ロゴ、「Copyright 2016-2017」、クレジット (名前と 道具の 一覧)、READY!・GEMS・LEVEL・PRESS START・PAUSE は やさしい 英語 なので そのままです。

## 訳した 文

| 場面 | 元 (英語) | 日本語 |
|---|---|---|
| はじめの 話 1 | One day, a duck named waddles was out in the pond with his family. his son's birthday had just passed, and they were about to go to the humans for bread. then, suddenly, disaster struck. in a bright flash of light, everything disappeared! | あるひ、ワドルズ という アヒルは かぞくと いけに いました。 むすこの たんじょうびが すぎた ばかりで、みんなで にんげんに パンを もらいに いく ところ でした。 そのとき とつぜん、たいへんな ことが おきました。 ぴかっと ひかりが はしって、 なにもかも きえて しまったのです! |
| はじめの 話 2 | Worriedly, waddles left the pond. he asked the first duck he saw for help. "excuse me, but have you seen my wife or kids?" he asked. "howard, you don't have any kids. you've been floating in the pond alone all day. i'm getting worried." | しんぱいに なった ワドルズは いけを でて、さいしょに あった アヒルに たすけを もとめました。 「すみません、わたしの つまや こどもを みませんでしたか?」 と ワドルズは たずねました。 「ハワード、きみに こどもは いないよ。きょうは いちにちじゅう ひとりで いけに ういて いたよ。 だいじょうぶかい?」 |
| はじめの 話 3 | Now in a panic, waddles asked if the duck knew anyone that did time travel. "well, professor quack has been trying for years. he is always talking about how yellow gems could take you anywhere," the duck replied. waddles thanked the duck, and set off without another word. | あわてた ワドルズは、じかんを たびする ひとを しらないか アヒルに たずねました。 「そうだなあ、クワック はかせが なんねんも ためして いるよ。 きいろい ほうせきが あれば どこへでも いけると いつも はなして いる。」と アヒルは こたえました。 ワドルズは おれいを いうと、 すぐに でかけました。 |
| おわり A (ふつう) 1 | After stepping on the teleporter, waddles opened his eyes to a very familiar lake. "dad!?" two older ducks exclaimed, running to greet him at full speed. "we thought we'd never see you again!" they yelled. | テレポーターに のった ワドルズが めを あけると、そこは よく しって いる みずうみでした。 「パパ!?」 おとなに なった 2わの アヒルが さけんで、いちもくさんに かけよって きました。 「もう あえないと おもってた!」 と ふたりは さけびました。 |
| おわり A (ふつう) 2 | "you two have grown up a lot. i'm proud to see you both." said waddles. "is your mother around?" he asked. "she passed away last year, dad. i'm sorry," his son somberly stated. | 「ふたりとも おおきく なったね。 りっぱに なって うれしいよ。」 と ワドルズは いいました。 「ママは いるかい?」と かれは たずねました。 「ママは きょねん なくなったんだ。 ごめんね、パパ。」と むすこが しずかに こたえました。 |
| おわり A (ふつう) 3 | "where is donald? how is he doing?" waddles followed up. after a brief silence, his daughter answered: "donald was hurt crossing the road a few weeks ago, dad... he didn't make it. i am so, so sorry." | 「ドナルドは どこ? げんきに して いるかい?」と ワドルズは つづけて たずねました。 すこし だまった あと、むすめが こたえました。「ドナルドは なんしゅうかんか まえに みちを わたって いて けがを したの。 パパ... たすからなかったの。 ほんとうに ごめんなさい。」 |
| おわり A (ふつう) 4 | "so what happened to you, anyway?" she continued. "you just kind of disappeared..." "if i'm honest, i don't know." waddles replied. "i am just so glad to see you both again. i will be here for you as long as i can." he finished. | 「それで パパは どう したの? きゅうに いなく なって。」 と むすめは つづけました。 「しょうじき いうと、よく わからないんだ。」と ワドルズ。 「また ふたりに あえて ほんとうに うれしいよ。これからは できる かぎり、ずっと そばに いるよ。」 と かれは いいました。 |
| おわり A (ふつう) 5 | Waddles often wondered if he could have done something differently to make things better. perhaps if he spent more time, or found more gems... still, waddles and his family lived a happy life together, quickly making up for lost time. thus ends the story of waddles the duck. | ワドルズは ときどき おもいました。 もっと じかんを かけるか、 ほうせきを もっと あつめて いたら もっと よく なったのでは ないか と。 それでも ワドルズと かぞくは しあわせに くらし、なくした じかんを すぐに とりもどしました。 こうして アヒルの ワドルズの おはなしは おしまい です。 |
| おわり B (ほんとう) 1 | As soon as waddles hit the water, his vision faded to black. he tried to open his eyes but nothing happened. then, there was silence. a long, eerie silence... | ワドルズが みずに ふれた とたん、 めの まえが まっくらに なりました。 めを あけようと しても、 なにも おきません。 それから しずかに なりました。 ながい、ぶきみな しずけさ でした。 |
| おわり B (ほんとう) 2 | Then came the screaming. his wife and children faded in. "... are you okay?" "you were hit by lightning!" "can you hear us!?" waddles felt a smile form on his face as his sight returned. | やがて さけびごえが きこえて、 つまと こどもたちが みえて きました。 「だいじょうぶ? かみなりに うたれたのよ! きこえる!?」 めが みえる ように なると、 ワドルズの かおに えがおが うかびました。 |
| おわり B (ほんとう) 3 | It felt like a miracle. not five minutes could have passed since his departure. once he found the energy to speak, he said, "i am okay. i am here." a look of relief formed across everyone's faces. | まるで きせきの ようでした。 でかけてから まだ 5ふんも たって いなかったのです。 ちからを ふりしぼって、かれは いいました。「だいじょうぶ。 ここに いるよ。」 みんなの かおに ほっと した ようすが うかびました。 |
| おわり B (ほんとう) 4 | His daughter spoke next, asking: "why are you smiling?" waddles paused for a moment before answering: "i thought i was a goner. i am just so glad to see you all again, and to still be here." | つぎに むすめが ききました。 「どうして わらって いるの?」 ワドルズは すこし だまってから こたえました。「もう だめかと おもったんだ。また みんなに あえて、まだ ここに いられて ほんとうに うれしいんだよ。」 |
| おわり B (ほんとう) 5 | Waddles and his family went on to live full, happy lives. he never told anyone about what happened. over time, he found himself wondering if it had ever happened at all. this didn't truly matter to waddles. he knew he got a second chance, and that was all that mattered to him. | ワドルズと かぞくは その あと しあわせに くらしました。 かれは この ことを だれにも はなしませんでした。そのうち、 ほんとうに あった ことなのか わからなく なって きました。 でも それは どうでも よかった のです。ワドルズは 2どめの チャンスを もらいました。それが かれに とって すべて でした。 |
| クレジット 2 (さいごの 行) | Thanks for playing! | あそんで くれて ありがとう! |
| はかせとの 会話 | Waddles, you've made it! This teleporter can send you back in time. | ワドルズ、よく きたね! この そうちで むかしに もどる ことが できるよ。 |
| はかせとの 会話 | It isn't the most precise, but it will get you close to your own time. | とても せいかく とは いえないが、 きみの じだいの ちかくまでは いける はずだ。 |
| はかせとの 会話 | Close to my own time? | わたしの じだいの ちかく? |
| はかせとの 会話 | Yes. It should have a margin of error around... 50 years. | そうだ。ずれは だいたい... 50ねん くらいかな。 |
| はかせとの 会話 | Is that as close as you can get? | それより ちかくは むり なの? |
| はかせとの 会話 | With more time and gems, I could get closer, but it would take years. | もっと じかんと ほうせきが あれば もっと ちかく できるが、 なんねんも かかって しまう。 |
| はかせとの 会話 | Are you ready? | じゅんびは いいかね? |
| はかせとの 会話 | Waddles, you've made it! | ワドルズ、よく きたね! |
| はかせとの 会話 | The panel upstairs can take you to the exact date and time you were taken from. | うえの きかいを つかえば、 きみが つれて いかれた その ひ、 その じかんに もどれるんだ。 |
| はかせとの 会話 | That's amazing! | すごい! |
| はかせとの 会話 | There is a catch, however... | ただし、ひとつ もんだいが ある... |
| はかせとの 会話 | When you go through, you will lose your ability to travel through dimensions. | そこを とおると、せかいを いどうする ちからが なくなる。 |
| はかせとの 会話 | The world around you may go a bit crazy. | まわりの せかいが すこし おかしく なるかも しれない。 |
| はかせとの 会話 | Try to get back to the place in time you came from, even if the path is unfamiliar. | みちが しらない ものに なって いても、きみが いた ときと ばしょへ もどるんだ。 |
| はかせとの 会話 | When you find it, you will be transported back to your own timeline. | そこに つけば、もとの じかんへ かえれる。 |
| はかせとの 会話 | So I can see my family again? | また みんなに あえるの? |
| はかせとの 会話 | Luck willing, yes. | うまく いけば、きっと。 |
| はかせとの 会話 | That is all I need to hear. | それが きければ いいんだ。 |
| はかせとの 会話 | I am ready. | じゅんびは できたよ。 |
| はかせとの 会話 | Good luck, Waddles. | がんばれ、ワドルズ。 |
| 題の 画面 | (足した 文) | にほんごばん (ひこうしき) |
| 会話の 名前 | Prof / Waddles | はかせ / ワドルズ |

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Waddles the Duck — Japanese version (unofficial)

A Japanese (kana) version of the NES platformer **Waddles the Duck** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/waddles-the-duck, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`e093e49`) and the original ROM `waddles.nes` (md5 `055b4c234f2a96273e015a815d6aa9cd`).
- `ja/waddles_ja.py` patches the original ROM into the Japanese one: `python3 ja/waddles_ja.py ja/waddles_ja.nes` (output md5 `98b1de2974c0a84739187b56d8547405`, reproducible).
  - The story screens (intro and both endings) are PackBits nametables; their text rows are rewritten in kana and repacked in place.
  - The title nametable gets a line 「にほんごばん (ひこうしき)」 ("Japanese version (unofficial)") and is moved to free space in the fixed bank.
  - The game uses CHR RAM, so the kana glyphs (Misaki font, `ja/kana8.json`) live in free PRG space and small routines in the fixed bank copy them
    to VRAM right after `load_menu` (intro, title and ending only; not the READY! screen) and after `load_graphics_data`
    (in-game, into tiles $80–$BF, which are never displayed during play). No RAM is used.
  - The professor's dialogue is replaced in place (same length).
- The logo, copyright line, credits, and easy English words (READY!, GEMS, LEVEL, PRESS START, PAUSE) stay in English. Gameplay is unchanged.
