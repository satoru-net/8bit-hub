# Gruniożerca 日本語版 (非公式)

> **権利は すべて 元の 作者に あります。** 8BIT-HUB は、翻訳などの 許可を もらって いる だけで、ライセンスの 権利は 持って いません。そのまま 利用できる ものでは なく、利用には 元の 作者の 許可が かならず 必要です (作者が 許可して いる ことと 条件は `LICENSE`)。
>
> **All rights belong to the original author.** 8BIT-HUB only has permission to translate (or modify) the game and holds no licensing rights. It is not free to use as is: you must have the original author's permission (`LICENSE` states what the author permits and on what conditions).

NES の 落ち物 アクション **Gruniożerca** の ポーランド語の 文字を、かなの 日本語に した 版です。

- 元の ゲーム: **Gruniożerca** — 作者 **Łukasz Kur** さん・**Ryszard Brzukała** さん (emunes.pl)
  - ソース: https://github.com/arhneu/gruniozerca
  - 作者が 元の ゲームに つけた ライセンス: The Unlicense (`LICENSE`)。ライセンスの 権利は 元の 作者に あります
  - おんがく: **Ozzed** さん。ライセンスは CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/)。
    この 日本語版でも おんがくの データは 1 バイトも 変えて いません
- この 日本語版は、リポジトリ (arhneu/gruniozerca) の 持ち主 **Arkadiusz Kamiński** さんから 2026-12-09 に メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- 遊ぶ: https://8bit-hub.satoru.net/run/gruniozerca_ja (8BIT-HUB)

## 元の ソース

作者の 元の ソースは、この リポジトリには **置いて いません**。作者の GitHub を 見て ください。

- [https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149](https://github.com/arhneu/gruniozerca/tree/42e94aa976af2230b43876f8c7aebd34a70a9149) (日本語版などを 作る ときに 使った 版、2017-02-08)

下の 説明に 出て くる `original/` は、これを 手もとに 置いた フォルダの ことです。

    rm -r original      # ここに ある のは README だけ / it only holds a README
    git clone https://github.com/arhneu/gruniozerca original
    git -C original checkout 42e94aa976af2230b43876f8c7aebd34a70a9149

元の ROM は この 中の `grunio.nes` です (md5 `5651506f011490c3b4844c75bef5f304`)。

The author's original source is **not included here**. See the author's GitHub (link above, commit `42e94aa`). Where this README says `original/`, it means a local copy made with the commands above; the original ROM is `grunio.nes` in it.

## 中身

| 場所 | 何か |
|---|---|
| `original/` (ここには 作者の ページへの リンクだけ) | 作者の 元の ソース (GitHub の いちばん 新しい コミット `42e94aa` を そのまま)。ライセンスは `original/LICENSE` |
| `original/grunio.nes` (ここには ありません) | 元の ROM (ソースに 入って いる もの。8BIT-HUB で 使って いる もの と 同じ) |
| `ja/gruniozerca_ja.nes` | 日本語版の ROM |
| `ja/gruniozerca_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/gruniozerca_ja.py ja/gruniozerca_ja.nes
```

元の ROM (`original/grunio.nes`、md5 `5651506f011490c3b4844c75bef5f304`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 文は 「PPU の 場所, 長さ, 字 …」 の 形。どれも 同じ 場所・同じ 長さの まま かなに 書きかえる (あまりは 空白)。
  画面に 送る 量が 元と 同じなので、時間の ながれも 元と 同じです
- 題の 画面の 名前表 (Title.nam) の 字を 書きかえ、「にほんごばん (ひこうしき)」を 足す
- 新しい 記録の 画面の 大きな 字 「NOWY GRUNIOREKORD」は、大きな かな 「しんきろく!」に する (元の 字と 同じ ふちどりの 形)
- 新しい 記録の 画面の ふきだし 「MLEM!」 (スプライトの 絵) は 「ペロッ!」に 描きなおす
- かなの 字形は、パターン表 0 の 空いて いる タイル ($B1〜) に 置く。英字・数字・記号は 元の ゲームの 字を 使う
- おんがくの データ (5 曲と 音の エンジン) は 元の ままか どうか、スクリプトの 中で 確かめて います

ロゴ (GRUNIOŻERCA)、名前 (ŁUKASZ KUR、RYSZARD BRZUKAŁA、EMUNES.PL 2016、OZZED、ARCHON・GREM・QZAK)、「CC BY-SA 3.0」は そのままです。
かんたんな 英語 (PRESS START、HI-SCORE、GAME OVER) も そのままです。

## 訳した 文

| 元 (ポーランド語) | 日本語 |
|---|---|
| EMUNES.PL DLA / GRAMYTATYWNIE | EMUNES.PL から / GRAMYTATYWNIE へ |
| EDYCJA ULTRA LIMITOWANA | ウルトラ げんていばん |
| DOBRE SERCE OKAZALI: | やさしい こころの ひとたち: |
| ARCHON, GREM I QZAK | ARCHON, GREM と QZAK |
| PAUZA | ポーズ |
| GRATULACJE! | おめでとう! |
| NOWY GRUNIOREKORD (大きな 字) | しんきろく! (大きな 字) |
| MLEM! (ふきだし) | ペロッ! |
| AUTORZY: | つくった ひと: |
| MUZYKĘ SKOMPONOWAŁ: | きょくを つくった ひと: |
| NA LICENCJI CC BY-SA 3.0 | CC BY-SA 3.0 ライセンス |
| (足した 文) | にほんごばん (ひこうしき) |

このゲームは チャリティーの オークションの ために 作られました (GRAMYTATYWNIE は その 集まりの 名前)。

## ライセンス

元の ゲームは **The Unlicense** (パブリックドメイン) です (`LICENSE`、作者が 決めた もの)。権利は すべて 元の 作者に あります。この サイトは 翻訳などの 許可を もらって いる だけで、ライセンスを 決める 権利は ありません。利用したい ときは、元の 作者に 聞いて ください。
おんがく (Ozzed さん) は **CC BY-SA 3.0** の まま です。かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# Gruniożerca — Japanese version (unofficial)

A Japanese (kana) translation of the Polish text in the NES game **Gruniożerca** by **Łukasz Kur** and **Ryszard Brzukała** of emunes.pl
(https://github.com/arhneu/gruniozerca, The Unlicense).
Music by **Ozzed**, licensed under CC BY-SA 3.0 (https://creativecommons.org/licenses/by-sa/3.0/); the music data is left byte-for-byte unchanged.
This is an unofficial translation, made with permission from Arkadiusz Kamiński, owner of the arhneu repository (by email, 2026-12-09); it is not affiliated with the authors.

- `original/` (not included here) holds the authors' source at the latest commit (`42e94aa`) and the original ROM (`grunio.nes`).
- `ja/gruniozerca_ja.py` patches the original ROM into the Japanese one: `python3 ja/gruniozerca_ja.py ja/gruniozerca_ja.nes`.
  Every text string is rewritten in place with the same address and length (padded with spaces), so the per-frame PPU upload and timing are unchanged.
  The title nametable gets 「にほんごばん (ひこうしき)」; the big "NOWY GRUNIOREKORD" banner becomes big outlined kana 「しんきろく!」;
  the "MLEM!" speech bubble sprite is redrawn as 「ペロッ!」. Kana (Misaki font, `ja/kana8.json`) go into unused tiles from $B1.
  The logo, names, "CC BY-SA 3.0" and simple English (PRESS START, HI-SCORE, GAME OVER) are kept. Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/gruniozerca_ja .
