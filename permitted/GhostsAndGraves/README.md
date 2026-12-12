# Ghosts And Graves 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の パズル ゲーム **Ghosts And Graves** を、かなの 日本語に した 版です。

- 元の ゲーム: **Ghosts And Graves** — 作者 **Anthony Bongers** さん
  - ソース: https://github.com/AnthonyBongers/GhostsAndGraves
  - 作者の サイト: https://bongers.ca/
  - 作者が 元の ゲームに つけた ライセンス: The Unlicense (パブリックドメイン)。ライセンスの 権利は 元の 作者に あります
- この 日本語版は、作者から 2026-12-09 に メールで 翻訳・改変の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/ghostsgraves_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4](https://github.com/AnthonyBongers/GhostsAndGraves/tree/73551ab5cfc3414f4227f156762ebaf5aa87b8b4) (日本語版などを 作る ときに 使った 版、2025-11-21)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/AnthonyBongers/GhostsAndGraves original
    git -C original checkout 73551ab5cfc3414f4227f156762ebaf5aa87b8b4

元の ROM (md5 `c4c595891e98a420384c9a45e711a392`) は 上の ソースには 入って いません。作者の ページや リリースの ものを `original/ghostsgraves.nes` に 置きます。

The author's original source is **not included here**. See the author's GitHub (link above, commit `73551ab`). Where this README says `original/`, it means a local copy made with the commands above, plus the original ROM saved as `original/ghostsgraves.nes` (md5 above).

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の タグ `release_1.0.3` を そのまま)。ライセンスは `original/LICENSE` |
| `original/ghostsgraves.nes` (ここには ありません) | 元の ROM (release 1.0.3) |
| `ja/ghostsgraves_ja.nes` | 日本語版の ROM |
| `ja/gg_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/gg_ja.py ja/ghostsgraves_ja.nes
```

元の ROM (`original/ghostsgraves.nes`、md5 `c4c595891e98a420384c9a45e711a392`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 遊び方の 14 ページと 全面クリアの 画面: 名前表 (RLE) を ほどいて 英語の 文字を 消し、かなを 書いて もどす
- 英語の 文字の タイル (A〜Z) を かなの タイルに 使う
- End / Time / World / TUTORIAL / GREAT / TIME UP の 絵を、同じ 大きさの かなの 絵に 描きなおす
- 題の 画面の 下に「にほんごばん (ひこうしき)」を 書く 小さな 手続きを、PRG の 空き ($F7C7〜) に 置く

作者の ロゴ・bongers.ca・SEL ボタンの 絵は そのままです。

## ライセンス

元の ゲームは **The Unlicense** です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Ghosts And Graves — Japanese version (unofficial)

A Japanese (kana) translation of the NES puzzle game **Ghosts And Graves** by **Anthony Bongers**
(https://github.com/AnthonyBongers/GhostsAndGraves, https://bongers.ca/, The Unlicense).
Made with the author's permission (by email, 2026-12-09); not affiliated with the author.
`original/` (not included here) holds the author's source at tag `release_1.0.3`; `ja/gg_ja.py` patches the original ROM into the Japanese one.
Play it at https://8bit-hub.satoru.net/run/ghostsgraves_ja .
