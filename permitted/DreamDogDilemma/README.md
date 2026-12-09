# Dream Dog Dilemma 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

ふしぎな 夢の せかいから 出る NES の ゲーム **Dream Dog Dilemma** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Dream Dog Dilemma** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 49 の 作品)
  - ソース: https://github.com/potatolain/dream-dog-dilemma
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717](https://github.com/potatolain/dream-dog-dilemma/tree/e573a6544895084fb48811733731361f2fa76717) (日本語版などを 作る ときに 使った 版、2025-08-06)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/dream-dog-dilemma original
    git -C original checkout e573a6544895084fb48811733731361f2fa76717

元の ROM (md5 `023acd1323f8dfa0fd753b2a76d507b6`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/dreamdog.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `e573a65`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/dreamdog.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `e573a65` を そのまま) |
| `original/dreamdog.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの。md5 `023acd1323f8dfa0fd753b2a76d507b6`) |
| `ja/dreamdog_ja.nes` | 日本語版の ROM (md5 `cbb71ad3ef9eb24106b6687e702a7048`) |
| `ja/dreamdog_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/dreamdog_ja.py ja/dreamdog_ja.nes
```

元の ROM の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。何回 作っても 同じ バイトに なります。

- 文字は ぜんぶ CHR バンク 0 (メニュー用) の タイルで 出ます。かなの 字形 (87 字) は、この バンクで 題の 絵が 使わない タイル ($60〜$DF の 一部) に 置きます。
  $E0〜$FF (わく・こわれた 文字の 演出で 出る タイル) は 使いません
- 会話 (人と 話す 文、18 こ) と put_str の 文字は 「文字コード − $20 = タイル」 なので、同じ 場所に 同じ 長さ 以下で 書きます。
  会話は 1 ページ 3 行 × 30 字で、ページの 数は 元と 同じです
- 「おはなし」「ひかりの ちゅうい」「おわり」の 画面は RLE の 名前表を ほどいて 書きかえ、元の 大きさ 以下に つめなおします
- 題の 画面は 「にほんごばん (ひこうしき)」の 1 行が ふえて 元の 場所に 入らない ので、固定バンクの うしろの 空き ($F710〜。
  DATA の あと、DMC の 前の 0 うめ) に 置き、`vram_unrle(title)` の 番地 (1 か所) を そこに 向けます

そのままの もの: ロゴ (Dream Dog Dilemma)、「Made for Ludum Dare 49」、スタッフ ロールの 画面 (名前と 道具の 名前)、
「- Paused -」(やさしい 英語)、ゲーム中の HUD の 「Layer 1」(どの 地形 バンクにも ある 絵の タイル なので)、
エラー画面 (ふつうは 出ない)、使われて いない こわれた 文 (corruptionText)。

## 訳した 文 (おもな もの)

| 元 | 日本語 |
|---|---|
| - Press Start - | - スタートで はじめる - |
| (足した 文) | にほんごばん (ひこうしき) |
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

ほかの 会話も ぜんぶ 訳して います (ぜんぶの 文は `ja/dreamdog_ja.py` の 中)。
ことば あそび (desert / dessert、FoE / foes、break) は そのままでは 訳せない ので、意味が 通る ように 書きかえました。

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Dream Dog Dilemma — Japanese version (unofficial)

A Japanese (kana) version of the NES Ludum Dare 49 game **Dream Dog Dilemma** by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/dream-dog-dilemma, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`e573a65`) and the original ROM `dreamdog.nes`
  (md5 `023acd1323f8dfa0fd753b2a76d507b6`).
- `ja/dreamdog_ja.py` patches the original ROM into the Japanese one (reproducible; md5 `cbb71ad3ef9eb24106b6687e702a7048`):
  `python3 ja/dreamdog_ja.py ja/dreamdog_ja.nes`.
  - 87 kana glyphs (Misaki font, `ja/kana8.json`) go into tiles of CHR bank 0 (the menu/text bank) that no screen uses
    ($60–$DF minus the title picture). $E0–$FF are left alone, since the "corrupted text" effect can show them.
  - All 18 NPC dialogues and the put_str strings are rewritten in place (same length or shorter, same number of pages).
  - The story, epilepsy-warning and ending screens are RLE nametables, decoded, edited and re-packed into their original space.
  - The title screen gains the line 「にほんごばん (ひこうしき)」 and no longer fits, so it is stored in the zero fill at the end
    of the fixed bank ($F710, after DATA and before DMC) and the single `vram_unrle(title)` pointer is redirected.
- Kept in English: the logo, "Made for Ludum Dare 49", the credits screen, "- Paused -", the HUD "Layer 1" label
  (it is drawn from tiles in every terrain CHR bank), the error screen, and the unused corruptionText strings. Gameplay is unchanged.
