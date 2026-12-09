# openNES Breakout 日本語版 (非公式)

NES の ブロックくずし **openNES Breakout** を、かなの 日本語に した 版です。

- 元の ゲーム: **openNES Breakout** — 作者 **Sebastian Dine** さん
  - ソース: https://github.com/sebastiandine/openNES-Breakout
  - ライセンス: zlib ライセンス (`LICENSE`)
- この 日本語版は、作者から 2026-12-09 に メールで 日本語版の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。
- ゲーム制作の ご依頼: retrogaming@sebastiandine.com / For game development commissions: retrogaming@sebastiandine.com
- 遊ぶ: https://emu.satoru.net/run/openbreakout_ja (8BIT-HUB)

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の いちばん 新しい コミット `1f7c6d3` を そのまま)。ライセンスは `original/LICENSE` |
| `original/openbreakout.nes` | 元の ROM (8BIT-HUB で 使って いる もの) |
| `ja/openbreakout_ja.nes` | 日本語版の ROM |
| `ja/openbreakout_ja.py` | 元の ROM から 日本語版を 作る スクリプト |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

## 作り方

```
python3 ja/openbreakout_ja.py ja/openbreakout_ja.nes
```

元の ROM (`original/openbreakout.nes`、md5 `deb6b95a36ac132af913c6cf6ad30d04`) の 文字の 部分だけを 書きかえます。ゲームの 動きは 変えて いません。

- 3 つの 画面 (はじめの ことば・題・ゲーム) の 名前表 (RLE) を ほどいて、英語の 文字を かなに 書きかえ、RLE に もどす。
  長く なった ものは PRG の 空き ($F000〜) に 置いて、ポインタを 直す
- かなの 字形は、背景の タイルの 空いて いて どの 画面でも 使わない 場所 ($C0〜) に 置く。英字・数字は 元の ゲームの 字を 使う
- 点数は 元の コードが 書くので、その 左に 「スコア」を 書く

ロゴ (openNES BREAKOUT) と 「Sebastian Dine,2017」は そのままです。

## 訳した 文

| 元 | 日本語 |
|---|---|
| in honor of / Steve Jobs / Steve Wozniak / & / Nolan Bushnell | スティーブ・ジョブズ / スティーブ・ウォズニアック / ノーラン・ブッシュネル / この 3にんに けいいを こめて |
| PRESS START | スタートを おしてね |
| SCORE: (ゲームの 上) | スコア: |

ゲームオーバーの 画面 (GAME OVER! / SCORE) は、元の 英語の まま です。
| (足した 文) | にほんごばん (ひこうしき) |

## ライセンス

元の ゲームと 同じ **zlib ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ zlib ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# openNES Breakout — Japanese version (unofficial)

A Japanese (kana) translation of the NES game **openNES Breakout** by **Sebastian Dine**
(https://github.com/sebastiandine/openNES-Breakout, zlib license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.
This is an altered version of the original software.

For game development commissions: retrogaming@sebastiandine.com

- `original/` holds the author's source at the latest commit (`1f7c6d3`) and the original ROM used on 8BIT-HUB.
- `ja/openbreakout_ja.py` patches the original ROM into the Japanese one: `python3 ja/openbreakout_ja.py ja/openbreakout_ja.nes`.
  It unpacks the RLE nametables (dedication, title, game; the game over screen stays in English), replaces the English text with kana (Misaki font, `ja/kana8.json`)
  in unused background tiles, and repacks them (moved to free PRG space at $F000 when larger). Gameplay is unchanged.
- Play it at https://emu.satoru.net/run/openbreakout_ja .
