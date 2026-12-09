# Fluffy Space Escape 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

ほうせきを 運んで テレポーターを 動かし、うさぎを 家に 帰す NES の パズルゲーム **Fluffy Space Escape** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Fluffy Space Escape** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 40 の 作品)
  - ソース: https://github.com/potatolain/ld40
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d](https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d) (日本語版などを 作る ときに 使った 版、2024-01-26)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/potatolain/ld40 original
    git -C original checkout 902369363a1f539f193f9f858297e7ec8616d21d

元の ROM (md5 `f24fb1ba0e886741f4a73276bfed5d1a`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/fluffyspace.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `9023693`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/fluffyspace.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `9023693` を そのまま) |
| `original/fluffyspace.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/fluffyspace_ja.nes` | 日本語版の ROM |
| `ja/fluffyspace_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/fluffyspace_ja.py ja/fluffyspace_ja.nes
```

元の ROM (`original/fluffyspace.nes`、md5 `f24fb1ba0e886741f4a73276bfed5d1a`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `ad896b4315b60cd93fddb934d468bcd0` です (何回 作っても 同じ)。

- 文は put_str で 書かれて います。新しい 文を PRG バンク 0 の 空き ($9E20〜) に 置き、put_str に わたす 文の 場所を そこに 向けます。
  いくつかは 行の 中の 位置も かえます。元の 文は そのまま 残ります
- クリアと ミスの 箱は、文の すぐ あとに 枠を 書くので、文の 長さは 元と 同じに します (空白で うめる)
- 題の 画面: 名前表 (RLE) を ほどいて 行 25 に 「にほんごばん (ひこうしき)」を 足し、もう 一度 RLE に して 固定バンクの 空き ($E200〜) に 置きます
- ゲーム中の 下の 欄は、絵の タイルを 1 つずつ 置く 命令の 数字 (lda #) を かえて 「はやさ:」「ほうせき:」に します
- かなの 字形は、CHR の 空いて いて どの 画面でも 使わない タイルに 描きます (ちかちか 切りかえる 前半と 後半の 両方)

そのままの もの: 題名 「Fluffy Space Escape」、「A Ludum Dare 40 Game」、ポーズの 「Paused / Continue / Reset」(やさしい 英語)、
おわりの 画面の 作った 日・ビルド番号の 行、「Ludum Dare 40」(イベントの 名前)。

## 訳した 文

| 元 | 日本語 |
|---|---|
| The year is 2248. | ときは 2248ねん。 |
| You are a rabbit, and | あなたは うさぎ です。 |
| have been transported | テレポーターの こしょうで |
| into space after a | うちゅうに とばされて |
| teleporter mishap. | しまいました。 |
| You must fight your | うちゅうを すすんで |
| way through space to | いえに かえりましょう。 |
| make your way home. | (空き行) |
| You can use gems to | ほうせきを つかうと |
| activate teleporters, | テレポーターが うごきます。 |
| but beware; they are | でも ほうせきは おもい! |
| heavy! If you carry | たくさん もつと |
| too many, you will | うごくのが とても |
| slow down a lot! | おそく なって しまいます! |
| Good luck! | がんばって! |
| Level Complete! | ステージ クリア! |
| Bunny Didn't / Make it... | うさぎは ぶじに / かえれなかった... |
| Congratulations! | おめでとう! |
| Our hero was able to / return home safely / thanks to your / quick thinking! | きみの おかげで / うさぎは ぶじに / いえに かえれました! |
| Your quest is now / over. | これで ぼうけんは / おしまい です。 |
| - Stats - | - きろく - |
| Deaths: NONE! / Deaths: | ミス: なし! / ミス: |
| Made in 48 hours / for Ludum Dare 40 | Ludum Dare 40 の ために / 48じかんで つくりました |
| Thanks for playing! | あそんで くれて ありがとう! |
| Speed: | はやさ: |
| Gems: | ほうせき: |
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Fluffy Space Escape — Japanese version (unofficial)

A Japanese (kana) version of the NES puzzle game **Fluffy Space Escape** (Ludum Dare 40) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/ld40, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`9023693`) plus the original ROM `fluffyspace.nes`
  (md5 `f24fb1ba0e886741f4a73276bfed5d1a`).
- `ja/fluffyspace_ja.py` patches the original ROM into the Japanese one: `python3 ja/fluffyspace_ja.py ja/fluffyspace_ja.nes`
  (output md5 `ad896b4315b60cd93fddb934d468bcd0`, reproducible).
  New strings go into free space in PRG bank 0 ($9E20–) and each put_str call is pointed at them (some also get a new column);
  boxed messages keep their original length so the frame drawn after them stays aligned.
  The title nametable is decoded, 「にほんごばん (ひこうしき)」 is added on row 25, and the re-encoded copy lives in free space in the fixed bank ($E200–).
  The in-game HUD labels become 「はやさ:」「ほうせき:」 by changing the tile immediates.
  Kana (Misaki font, `ja/kana8.json`) are drawn into CHR tiles that no screen, level or sprite uses, in both 4K halves.
- Kept in English: the game title, "A Ludum Dare 40 Game", the pause menu (Paused / Continue / Reset — easy words),
  the build date/number lines on the ending screen, and the event name "Ludum Dare 40". Gameplay is unchanged.
