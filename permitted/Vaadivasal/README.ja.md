# Vaadivasal (வாடிவாசல்) 日本語版 (非公式の 訳)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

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

下の 説明に 出て くる [`original/`](original/) は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ
    git clone https://github.com/DineshRichard/Vaadivasal-NES original
    git -C original checkout 8a1f6d9c91fb81b635ac30238291713635ed3781

元の ROM (md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/vaadivasal.nes` に 置きます。

## 中身

| 場所 | 何か |
|---|---|
| [`original/`](original/) (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `8a1f6d9` を そのまま)。ライセンスは `original/LICENSE` |
| `original/vaadivasal.nes` (ここには ありません) | 元の ROM |
| `ja/vaadivasal_ja.nes` | 日本語版の ROM |
| [`ja/vaadivasal_ja.py`](ja/vaadivasal_ja.py) | 元の ROM から 日本語版を 作る スクリプト |
| [`ja/kana8.json`](ja/kana8.json) | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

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

元の ゲームは **MIT ライセンス** です ([`LICENSE`](LICENSE)、作者が 決めた もの)。権利は すべて 元の 作者に あります。使う ときは、この ライセンスに したがって ください。`original/android/` の 中の Android アプリは GPL v2 の 部分を ふくみます (`original/android/NOTICE.md`)。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
