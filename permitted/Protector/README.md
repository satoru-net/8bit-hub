# Protector 日本語版 (非公式)

> **そのまま 利用できる ものでは ありません。** この ゲームは 作者の もので、利用には 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。8BIT-HUB が もらった 許可は、あなたには 及びません。
>
> **Not free to use as is.** This game belongs to its author, and you must have the author's permission to use it (`LICENSE` states what the author permits and on what conditions). The permission given to 8BIT-HUB does not extend to you.

NES の シューティング **Protector** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Protector** — 作者 **Khopa** さん (Ludum Dare 46、2020 年)
  - ソース: https://github.com/Khopa/protector_ldjam46
  - 作者が 元の ゲームに つけた ライセンス: MIT (`LICENSE`)。日本語版など、この サイトで 足した 部分の ライセンスでは ありません (下の「ライセンス」を 見て ください)
- この 日本語版は、作者から 2026-12-11 に 翻訳の 許可を もらって 作りました。作者が 作った ものでは ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/protector_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソースと ROM (コミット `983d6ce`) |
| `ja/protector_ja.nes` | 日本語版の ROM |
| `ja/protector_ja.py` | 元の ROM から 日本語版を 作る スクリプト。しくみは はじめの 説明に あります |
| `ja/kana8.json` | かなの 字形 (8×8)。美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/protector_ja.py ja/protector_ja.nes
```

文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。できる ROM の md5 は `be4a239dc0da7ed4fa3ba0eb5c13be98` です。

## 訳した 文

| 元 | 日本語 |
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
| (足した 文) | にほんごばん (ひこうしき) |

題の ロゴ、「#LDJAM 46 ENTRY」「BY KHOPA」は そのままです。

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。この サイトで 足した 部分 (日本語版の スクリプト) は MIT では ありません。Copyright (c) 2026 satorunet, all rights reserved。使いたい ときは 先に 聞いて ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Protector — Japanese version (unofficial)

A Japanese (kana) version of the NES game **Protector** by **Khopa** (https://github.com/Khopa/protector_ldjam46, MIT), made with the author's permission (by email, 2026-12-11). It is an unofficial translation.

`ja/protector_ja.py` patches the original ROM (`original/protector.nes`): `python3 ja/protector_ja.py ja/protector_ja.nes`. Only text, text screens and unused background tiles change; gameplay is the same.
Play it at https://8bit-hub.satoru.net/run/protector_ja .
