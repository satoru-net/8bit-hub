# Vaadivasal (வாடிவாசல்) 日本語版 (非公式の 訳)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

タミル語の NES ゲーム **Vaadivasal (வாடிவாசல்)** の 文字を、かなの 日本語に した **非公式の 日本語訳** です。
タミルの 牛の まつり 「ジャッリカットゥ」の ゲームです。

- 元の ゲーム: **Vaadivasal** — 作者 **Dinesh Richard** さん
  - ソース: https://github.com/DineshRichard/Vaadivasal-NES
  - 作者の サイト: https://simulatedsphere.com
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。作者が 作った ものでは ない、**非公式の 日本語訳** です。
- 遊ぶ: https://8bit-hub.satoru.net/run/vaadivasal_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781](https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781) (日本語版などを 作る ときに 使った 版、2026-10-06)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/DineshRichard/Vaadivasal-NES original
    git -C original checkout 8a1f6d9c91fb81b635ac30238291713635ed3781

元の ROM (md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/vaadivasal.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `8a1f6d9`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/vaadivasal.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `8a1f6d9` を そのまま)。ライセンスは `original/LICENSE` |
| `original/vaadivasal.nes` (ここには ありません) | 元の ROM |
| `ja/vaadivasal_ja.nes` | 日本語版の ROM |
| `ja/vaadivasal_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/vaadivasal_ja.py ja/vaadivasal_ja.nes
```

元の ROM (`original/vaadivasal.nes`、md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 4 つの 画面 (題・アリーナ・まけ・かち) の 名前表の、タミル語の 文字の 場所に かなを 書く
- かなの 字形は、タミル語の 文字が あった タイルと 空いて いる タイルに 置く。「まけ」「かち!」は 2 ばいの 大きさ
- 作者の ロゴ (வாடிவாசல்) は そのまま。下に 読み方 「ヴァーディヴァーサル」を 足す

## 訳した 文

| 元 (タミル語) | いみ | 日本語 |
|---|---|---|
| START'ஐ அழுத்தவும் | START を おして | スタートを おしてね |
| உயிர் | いのち | いのち |
| பிடிபட்ட காளை | つかまえた 牛 | つかまえた うし |
| தோல்வி | まけ | まけ |
| வெற்றி | かち | かち! |
| (足した 文) | | ヴァーディヴァーサル (ロゴの 読み方) |
| (足した 文) | | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームは **MIT ライセンス** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。`original/android/` の 中の Android アプリは GPL v2 の 部分を ふくみます (`original/android/NOTICE.md`)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Vaadivasal (வாடிவாசல்) — Japanese version (unofficial translation)

An **unofficial Japanese translation** of **Vaadivasal**, the Tamil NES game by **Dinesh Richard**
(https://github.com/DineshRichard/Vaadivasal-NES, https://simulatedsphere.com, MIT license).
The Tamil in-game text has been translated into Japanese kana. This is not an official release by the author;
it was made with the author's permission (by email, 2026-12-09).

- `original/` (not included here) holds the author's source at the latest commit (`8a1f6d9`) and the original ROM.
- `ja/vaadivasal_ja.py` patches the original ROM into the Japanese one: `python3 ja/vaadivasal_ja.py ja/vaadivasal_ja.nes`.
  It rewrites the Tamil text in the four uncompressed nametables (title, arena, defeat, victory) and draws the kana
  (Misaki font, `ja/kana8.json`) into the tiles that held the Tamil text plus unused tiles. The author's logo is kept,
  with a katakana reading below it, and the title screen shows 「にほんごばん (ひこうしき)」 ("Japanese version, unofficial").
  Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/vaadivasal_ja .
