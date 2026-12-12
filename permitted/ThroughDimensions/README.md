# Through Dimensions 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の アクションパズル **Through Dimensions** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Through Dimensions** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 48 の 作品)
  - ソース: https://github.com/potatolain/through-dimensions
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 作者が 2026-12-10 に、ゲームの 中の 作者名を なおした ROM を 送って くれました。この 日本語版は その 新しい ROM から 作ります。
- 遊ぶ: https://8bit-hub.satoru.net/run/throughdim_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478](https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478) (日本語版などを 作る ときに 使った 版、2026-12-09)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/through-dimensions original
    git -C original checkout 791489f0181d4309be1f5d68d4c41377b3292478

元の ROM (md5 `9f4f86de1ed667da37a108f791f29a5f`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/throughdim.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `791489f`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/throughdim.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `791489f`「Fixing attribution」を そのまま)。ライセンスは `original/LICENSE` |
| `original/throughdim.nes` (ここには ありません) | 元の ROM (作者が 送って くれた もの。8BIT-HUB で 使って いる もの と 同じ) |
| `ja/throughdim_ja.nes` | 日本語版の ROM |
| `ja/throughdim_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/throughdim_ja.py ja/throughdim_ja.nes
```

元の ROM (`original/throughdim.nes`、md5 `9f4f86de1ed667da37a108f791f29a5f`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `0c25e57521205fc8dc06368c89ac97f3` です。

- 画面 (題・おはなし・まくあいの 文・おわり・クレジット) は、元の ソースの `graphics/*.nam` の 文字を かえて、同じ 形 (neslib の RLE) で 圧縮しなおし、元の 場所に 入れます
- かなの 字形は、その 画面が 使う CHR バンク (0 と $A) の 空いた タイル ($60〜) に 置きます
- 「- Paused -」は プログラムの 中の 文字なので、同じ 長さで かなの タイルに 書きかえます
- 題の 画面に 「にほんごばん (ひこうしき)」を 足すと データが 16 バイト 長く なるので、固定バンクの 空き ($F870〜) に 置き、題の 画面を 読む ところの 2 バイトを 書きかえます
- 「さけめの おく」の 画面も 空きに 置き、まくあいの 表の 2 バイトを 書きかえます。元の ゲームの 音の ドライバが、クリアの 画面に うつる ときに この 画面の データを 音の データとして 読むので、元の バイトを のこして 音も 元と 同じに します

題名 「Through Dimensions」、作者名 「@IGW Games」「2021 @IGWGames」、「Made for Ludum Dare 48」「For Ludum Dare 48」は そのままです。
画面の 上の 「Gems」「Layer」は 「ほうせき」「レイヤー」に しました。2 つの ことばは 「e」の タイル ($EE) を 共有して いるので、「Gems」の 2 字目だけ 使われて いない タイル $EA に かえ (lda #$EE → lda #$EA の 1 バイト)、遊ぶ 画面の CHR バンク (29 個) の 字形を 入れかえて います。

## 訳した 文

| 元 | 日本語 |
|---|---|
| - Press Start - | - スタートで はじめる - |
| (足した 文) | にほんごばん (ひこうしき) |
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

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Through Dimensions — Japanese version (unofficial)

A Japanese (kana) version of the NES action/puzzle game **Through Dimensions** (a Ludum Dare 48 entry) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/through-dimensions, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
It is built from the corrected ROM the author sent on 2026-12-10 (with the fixed in-game attribution).

- `original/` (not included here) holds the author's source at the latest commit (`791489f`, "Fixing attribution") and the original ROM `throughdim.nes`
  (md5 `9f4f86de1ed667da37a108f791f29a5f`).
- `ja/throughdim_ja.py` patches the original ROM into the Japanese one: `python3 ja/throughdim_ja.py ja/throughdim_ja.nes`
  (output md5 `0c25e57521205fc8dc06368c89ac97f3`).
  The text screens are rebuilt from the source `.nam` files with kana (Misaki font, `ja/kana8.json`) drawn into free tiles of CHR banks 0 and $A,
  then RLE-compressed back in place. The title screen (which grows by 16 bytes with the added 「にほんごばん (ひこうしき)」 line) and the
  "where will this end" screen are placed in free space of the fixed bank ($F870–) and their two pointer bytes are updated.
  The original bytes of the latter are kept because the original sound driver reads them as data when the game moves to the ending.
  "- Paused -" is rewritten in place with the same length. Gameplay is unchanged.
- Kept in English: the title "Through Dimensions", the credits "@IGW Games" / "2021 @IGWGames", and the Ludum Dare lines.
- The HUD labels "Gems" / "Layer" are now 「ほうせき」 / 「レイヤー」. The two words shared the "e" tile ($EE), so the second letter of "Gems"
  now uses the unused tile $EA (one byte: lda #$EE → lda #$EA), and the glyphs are replaced in the 29 gameplay CHR banks.
- Play it at https://8bit-hub.satoru.net/run/throughdim_ja .
