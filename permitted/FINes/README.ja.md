# FINes 日本語版 (非公式)

English: [README.md](README.md)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、ライセンスで 自由に 使える ゲームでも、かならず 元の 作者の 許可を もらってから のせて います。使う ときは、作者が 決めた ライセンス ([`LICENSE`](LICENSE)) に したがって ください。

NES の 水そう ゲーム **FINes** を、かなの 日本語に した 版です。

- 元の ゲーム: **FINes** — 作者 **Adam Gastineau** さん (おんがく: Erithe さん)
  - ソース: https://github.com/agg23/FINes
  - 作者が 元の ゲームに つけた ライセンス: MIT ライセンス (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 作者に よると、この ゲームは まだ とちゅう (完成して いない) です。
- 遊ぶ: https://8bit-hub.satoru.net/run/fines_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c](https://github.com/agg23/FINes/tree/1e7bc43bfeee67198d2dc21dcbf625552ce8866c) (日本語版などを 作る ときに 使った 版、2021-02-28)

下の 説明に 出て くる [`original/`](original/) は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ
    git clone https://github.com/agg23/FINes original
    git -C original checkout 1e7bc43bfeee67198d2dc21dcbf625552ce8866c

元の ROM (md5 `ee6d6e24e0dcf659da8b919fda3eb853`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/fines.nes` に 置きます。

## 中身

| 場所 | 何か |
|---|---|
| [`original/`](original/) (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `1e7bc43` を そのまま)。ライセンスは `original/LICENSE` |
| `original/fines.nes` (ここには ありません) | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/fines_ja.nes` | 日本語版の ROM |
| [`ja/fines_ja.py`](ja/fines_ja.py) | 元の ROM から 日本語版を 作る スクリプト |
| [`ja/kana8.json`](ja/kana8.json) | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/fines_ja.py ja/fines_ja.nes
```

元の ROM (`original/fines.nes`、md5 `ee6d6e24e0dcf659da8b919fda3eb853`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 文は 元と 同じ 長さ (足りない ぶんは 空白) で、元と 同じ 場所に 書く。コードの 中の 長さは かえない。
  2 行の 文は 改行の 場所も 元と 同じ なので、文を 書く 時間も 元と 同じ
- CHR の バンク 1 (メニュー) と バンク 0/2/3 (題・すいそう) に、それぞれ かなの 字形を 置く。
  場所は、訳して 使わなく なった 英字・空いた タイル・その バンクの 画面に 出ない 水草の 絵の タイル
- 題の 画面: 上の 帯を 書く ループを 速く して、あまった 時間で 「にほんごばん (ひこうしき)」を 書く。
  のこりは 待ちで うめて、元と ぴったり 同じ 時間に する (PRG の 空き $F700〜 に 置く)

ロゴ (FINes)、「NESDev Comp 2021 Edition」、「Music by Erithe」、ゲームオーバーの 大きな ロゴ (fin) は そのままです。
かんたんな 英語 (Page・Day・Back・H:・CO2:) も そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Spectating aquarium / (ST)+(SE) to exit | すいそうを ながめる / (ST)+(SE) で もどる |
| Placing plant | みずくさを おく |
| Owned Fish: Page / Owned Fish: None | かっている さかな Page / さかなは いません |
| Dead | しんだ |
| Sex: Male / Female | オス / メス |
| Age: / Owned for: / 25 days | とし: / かってから: / 25にち |
| Coloring: Dull / Fair / Average / Colorful / Vibrant | いろ: くすんだ / まあまあ / ふつう / きれい / あざやか |
| Source: Purchased / Bred | どこから: おみせ / うまれた |
| Health: / Hunger: / Deceased | けんこう: / おなか: / しんでいる |
| Sell | うる |
| Dispose of body | すいそうから だす |
| Aquarium statistics | すいそうの ようす |
| Ammonia: / Oxygen: | アンモニア: / さんそ: |
| Total time: / Total fish: / Total plants: | じかん: / さかなの かず: / みずくさの かず: |
| Income: / Expenses: / Sales: / Daily bonus: | しゅうにゅう: / ししゅつ: / うりあげ: / まいにちの ボーナス: |
| Fish / Plants (お店) | さかな / みずくさ |
| Any / M/F (ねだん) | どれか / えらぶ |
| Coming soon | じゅんび ちゅう |
| No room | ばしょが ない |
| Tetra / Rasbora / Cory / Betta | テトラ / ラスボラ / コリ / ベタ |
| Rotala / Anubias / M. Sword / S.taria / A. Sword / Marimo | ロタラ / アヌビアス / ミクロソード / サジタリア / アマゾンソード / マリモ |
| Better luck next time | ざんねん! また がんばろう |
| High ammonia harms fish the most | アンモニアが おおいと さかなが よわるよ |
| Oxygen levels need to be kept within a range | さんその りょうは おおすぎず すくなすぎず |
| (足した 文) | にほんごばん (ひこうしき) |

「Any」は オスか メスかを えらべない ねだん、「M/F」は オスか メスかを えらぶ ねだん です。
コリ (コリドラス) は 4 字に 入る ように みじかく しました。

## ライセンス

元の ゲームは **MIT ライセンス** です ([`LICENSE`](LICENSE)、作者が 決めた もの)。権利は すべて 元の 作者に あります。使う ときは、この ライセンスに したがって ください。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。
