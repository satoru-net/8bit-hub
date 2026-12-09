# Closing In: Barney's Daring Escape 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の アクションゲーム **Closing In: Barney's Daring Escape** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Closing In: Barney's Daring Escape** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 42 で 48 時間で 作られた ゲーム)
  - ソース: https://github.com/potatolain/daring-escape
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d](https://github.com/potatolain/daring-escape/tree/88efb873cd6bc2e6d8f8dea8a100576e7c3a232d) (日本語版などを 作る ときに 使った 版、2024-01-26)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/daring-escape original
    git -C original checkout 88efb873cd6bc2e6d8f8dea8a100576e7c3a232d

元の ROM (md5 `db66ba50a468adca8955ec41555c81c2`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/daringescape.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `88efb87`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/daringescape.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `88efb87` を そのまま) |
| `original/daringescape.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/daringescape_ja.nes` | 日本語版の ROM |
| `ja/daringescape_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/daringescape_ja.py ja/daringescape_ja.nes
```

元の ROM (`original/daringescape.nes`、md5 `db66ba50a468adca8955ec41555c81c2`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `e6599a597498d2b491fb41bede745133` です。

- 文字は 「文字コード - 0x20」 が タイル番号。メニュー用の CHR (バンク 0) の 空いて いる タイル $60〜$DF に かなを 描き、文字コード $80〜$FF で 書く
- 文字列は 元の 場所に 上書き。入らない もの (「いいえ」) は PRG バンク 2 の 空き ($BE20〜) に 置き、呼ぶ 側の アドレスを 書きかえる
- 会話は 1 行 30 字 × 3 行で 1 ページ。どれも 元の 長さに 入る
- 題の 画面: 「Press Start」 を 書く put_str の あとに、もう 1 回 put_str で 「にほんごばん (ひこうしき)」 を 書く 小さな 手続き (バンク 2 の 空き)

題名 (Closing In! / Barney's Daring Escape)、「Copyright 2018 @igwgames」、「Made in 48hrs for #LDJAM 42」、Game Over、
クレジットの 名前と 道具の 名前、URL、「- NES Starter Kit -」 は そのままです。こわれた ときだけ 出る 開発用の エラー画面も 英語の ままです。

## 訳した 文

| 元 | 日本語 |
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
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Closing In: Barney's Daring Escape — Japanese version (unofficial)

A Japanese (kana) version of the NES game **Closing In: Barney's Daring Escape** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/daring-escape, MIT license), made for Ludum Dare 42.
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`88efb87`) and the original ROM `daringescape.nes` (md5 `db66ba50a468adca8955ec41555c81c2`).
- `ja/daringescape_ja.py` patches the original ROM into the Japanese one (md5 `e6599a597498d2b491fb41bede745133`): `python3 ja/daringescape_ja.py ja/daringescape_ja.nes`.
  Kana glyphs (Misaki font, `ja/kana8.json`) go into the unused tiles $60–$DF of the menu CHR bank and are written as character codes $80–$FF
  (the engine draws character code − 0x20). Strings are overwritten in place; the one that does not fit (「いいえ」) moves to free space in PRG bank 2 ($BE20–)
  and its caller's pointer is updated. All dialogue (30 × 3 characters per page) fits in the original space.
  A small routine chained after the "Press Start" put_str writes 「にほんごばん (ひこうしき)」 on the title screen.
- Kept in English: the title, the copyright / @igwgames / Ludum Dare lines, Game Over, credit names and tool names, URLs, and the developer crash screen. Gameplay is unchanged.
