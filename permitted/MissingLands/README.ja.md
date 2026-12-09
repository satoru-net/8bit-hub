# Missing Lands 日本語版 (非公式)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

ちいさな カエルが ばらばらに なった せかいの かけらを あつめる NES の ゲーム **Missing Lands** に、かなの 日本語を 足した 版です。

- 元の ゲーム: **Missing Lands** — 作者 **IGW Games (Sarah Parker)** さん (Ludum Dare 38 で 48 時間で 作られた ゲーム)
  - ソース: https://github.com/potatolain/missing-lands
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-10 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

遊ぶ: https://8bit-hub.satoru.net/run/missinglands_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87](https://github.com/potatolain/missing-lands/tree/f6394cec82c3d3f7fdd9fc141ed7f029efd6df87) (日本語版などを 作る ときに 使った 版、2024-01-26)

下の 説明に 出て くる [`original/`](original/) は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ
    git clone https://github.com/potatolain/missing-lands original
    git -C original checkout f6394cec82c3d3f7fdd9fc141ed7f029efd6df87

元の ROM (md5 `ea9600ffee6fec0a635d66975d296023`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/missinglands.nes` に 置きます。

## 中身

| 場所 | 何か |
|---|---|
| [`original/`](original/) (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `f6394ce` を そのまま) |
| `original/missinglands.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/missinglands_ja.nes` | 日本語版の ROM |
| [`ja/missinglands_ja.py`](ja/missinglands_ja.py) | 元の ROM から 日本語版を 作る スクリプト |
| [`ja/kana8.json`](ja/kana8.json) | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/missinglands_ja.py ja/missinglands_ja.nes
```

元の ROM (`original/missinglands.nes`、md5 `ea9600ffee6fec0a635d66975d296023`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。
できる ROM の md5 は `cde8194f770342a27a642bbb77cbbfc7` です (何回 作っても 同じ)。

- 画面の 文は ぜんぶ `put_str` で 書かれて います。文字列は バンク 0 の $8003〜$8287 に 並んで いるので、
  ここを 日本語の 文字列で 詰めなおし、`put_str` を 呼ぶ ところの 番地を 書きかえます。まん中に そろえる 行は 書く 場所も かえます
- かなの 字形は、題や 説明の 画面で 使う CHR バンク 0 の 空いた タイル ($60〜) に 置きます。英数字と 記号は 元の フォントの ままです
- 遊ぶ 画面の 下の 「Health:」「World Chunks:」は 1 字ずつ タイル番号を 書く コードなので、その 番号を かなの タイルに かえます。
  かなは CHR バンク 2 の、空いて いて どの ステージの マップでも 使わない タイルに 置きます
- 「にほんごばん (ひこうしき)」は 題の 画面の 題の 下 (行 9) に 出します。そのため、ビルド情報の いちばん 下の 行
  「Commit counter: 45」は 出なく なりました (書く 呼び出しを この 文に つかいました)

題名 「- Missing Lands -」と 「GAME OVER!」は そのままです。ビルド情報 (「Built: ...」「Build #44 (...)」) も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| - Press Start - | - スタートで はじめる - |
| Ludum Dare 38 Entry | Ludum Dare 38 の さくひん |
| Commit counter: 45 | にほんごばん (ひこうしき) |
| You are a tiny frog trapped | きみは ちいさな せかいに |
| in a tiny world. | とじこめられた ちいさな カエル。 |
| You remember a time where | むかしは せかいが とても |
| your world was vast. | ひろかった ことを おぼえて いる。 |
| The pieces of that world | その せかいの かけらが |
| are scattered around you. | まわりに ちらばって いる。 |
| Can you restore this world | せかいを もとの すがたに |
| to its former glory? | もどせる かな? |
| Your quest has ended | きみの たびは おわった。 |
| Would you like to give | もう いちど |
|    it another try? | やって みる? |
| Level Complete! | ステージ クリア! |
| Congratulations! | おめでとう! |
| You have completed Missing | ぜんぶの ステージを |
| Worlds! | クリア しました! |
| By your diligence, the pieces | きみが がんばった おかげで |
| of your tiny world have come | ちいさな せかいの かけらが |
| back together. | ひとつに もどりました。 |
| Your journey is now over. | これで たびは おしまい です。 |
| Thanks for playing! | あそんで くれて ありがとう! |
| - Paused - | - ポーズちゅう - |
| Health: | たいりょく: |
| World Chunks: | せかいの かけら: |

## ライセンス

元の ゲームは **MIT ライセンス** です ([`LICENSE`](LICENSE)、作者が 決めた もの)。権利は すべて 元の 作者に あります。使う ときは、この ライセンスに したがって ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
