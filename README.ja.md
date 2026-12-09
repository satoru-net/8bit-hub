# 8BIT-HUB / RE-8 (日本語)

English: [README.md](README.md)

[8BIT-HUB (8bit-hub.satoru.net)](https://8bit-hub.satoru.net/) の ゲーム機 RE-8 の ソースと、そこで 動く 8 ビット ゲームの サンプルです。

> **本体は gitcode** ( https://git.satoru.net/emu-bit8-game/source/ ) です。GitHub ( https://github.com/satoru-net/8bit-hub ) は 自動で 同じ 中身に なる コピー です。
> The main repository is on gitcode; the GitHub repository is an automatic mirror.

RE-8 は、ブラウザの 中で 8 ビットの ゲーム機を エミュレータで 動かし、その 上で 自前の OS が 動く じっけんです。
プログラムは JavaScript (使える ものを しぼった もの) で 書き、RE-8 の コンパイラが 6502 の 機械語の ROM に します。
書いた プログラムは かならず ゲーム機の 中で 動きます。ページで そのまま JavaScript を 動かす ことは ありません。

## フォルダ

| フォルダ | 中身 |
|---|---|
| `re8/` | サイトの 本体 (8bit-hub.satoru.net に 置いて いる もの そのまま) |
| `samples/` | 自作の ゲームの ソース |
| `tools/` | サンプルを コマンドで ROM に する 道具 |
| `permitted/` | 作者の 許可を 得た ゲーム。`permitted/<題名>/original/` に 作者の 元の ソース、`ja/` に この サイトで 作った 日本語版 (ライセンスは それぞれの フォルダの `LICENSE`) |

## re8/

| ファイル | 中身 |
|---|---|
| `index.html` | ページ (ゲームの 一覧・ゲーム機の 画面・プログラムを 書く 画面) |
| `fcjs.js` | コンパイラ: JavaScript → 6502 の アセンブリ。自前の OS (画面・音・入力) も ここ |
| `asm.js` | 6502 の アセンブラ (2 パス) |
| `chip.js` | 仮想の 部品。ゲーム機の あいて いる 番地 $4018〜$401E に つなぎ、うた・読み上げ・タッチ・保存・ふるえる・音声入力を ページの 側で する |
| `font8.js` | 8×8 の 字 (英数字は 仮想 PC の BIOS の 字、かなと 記号は 美咲ゴシック第2) |
| `fit.js` | スマホで 画面を ちょうど よく 見せる |
| `run.cgi` | `/run/ID` の ページ (SNS の カード用に ゲームの 名前と 絵を 入れる) |
| `admin.cgi`・`admin/` | ゲームを のせる 前の、作者の 同意の 管理 (id/pw の 中)。同意を 得た ゲームだけを 公開の 一覧に 出す |
| `kana.cgi` | 音声入力で 聞きとった 漢字を ひらがなに する |
| `acorn.js` | JavaScript の パーサー (acorn、MIT) |
| `jsnes.min.js` | ゲーム機の エミュレータ (JSNES、Apache License 2.0) |

ゲームの 台帳・同意の 記録・ほかの 人の ゲームの ROM は 入れて いません。
歌声 (`/utau.js` など)・読み上げ (`/voice.mp3`)・ずんだもんの 絵と うごき (`/zunda.js`・`/live2d/zunda-*.png`。Live2D: ずんだもん、イラスト 坂本アヒル / モデリング Live2D Inc.) は、BASIC-HUB (basic.satoru.net) の ものを サーバーで 通して 使って います。この リポジトリには 入って いません。

## samples/

| ファイル | 中身 |
|---|---|
| `catch.js` | ほし キャッチ (アクション): おちて くる ほしを とり、いわを よける |
| `lights.js` | ぜんぶ けして (パズル): 5×5 の あかりを ぜんぶ 消す |
| `music.js` | おんがく ボックス (音楽だけ): クラシック 3 曲 (メロディは 著作権の 切れた 曲、3 パートの 編曲は この サイト) |
| `song.js` | ほしの こもりうた: 「うた チップ」で つくよみちゃんが 歌う (曲・歌詞とも 自作) |
| `quiz.js` | しゃべる クイズ: ずんだもんが もんだいを 読む。メニュー・タッチ・音声入力で こたえ、いちばん いい 点を 保存する |
| `demo.js` | RE-8 デモ: BASIC-HUB の トップの DEMO の 移植 (5 つの 場面、タッチで わ、ずんだもんと つくよみちゃん) |
| `gymno.js` | ジムノペディ 第 1 番 (サティ): BASIC-HUB の 作品の 移植。全曲を 3 パートに 編曲 |
| `suzume.js` | すずめの がっこう: BASIC-HUB の 作品の 移植。つくよみちゃんが 歌い、カラオケの 歌詞が 出る |

## 動かしかた

ページで:

1. https://8bit-hub.satoru.net/ を 開く
2. ≡ の メニューから プログラムの 画面に して、ファイルの 中身を はりつける
3. ▶ 実行

コマンドで ROM に する (node が いります):

    node tools/build.js quiz     # samples/quiz.js → samples/quiz.nes

できた ROM は、サイトに 置いて いる ROM と 同じ ものに なります。

## 使える もの (かんたんに)

- 整数 (-32768〜32767)、`let` `if` `while` `for` `function`、配列 (127 個まで)
- 画面: `tile.set` `tile.put` `sprite.set` `sprite.put` `sprite.hide` `scroll` `print` `palette.bg` `palette.sprite`
- 入力: `stick(0)` `strig(0)` `pad()`。2 人目は `stick(1)` `strig(1)` `pad(1)` (本物の ゲームパッドも つかえる。1 つめ = 1 人目、2 つめ = 2 人目)
- 音: `bgm("MML", "MML", "MML")` `bgm.stop()` `beep(高さ)`
- 仮想の 部品 (ゲーム機の あいて いる 番地 $4018〜$401E に つないだ もの。声などは ページの 側が つくる):
  - うた: `sing.load("歌詞つきの MML")` `sing.state()` `sing.go()` `sing.stop()`
  - 読み上げ: `talk("ことば", 速さ, 高さ, 音量)` (速さ 1〜30・高さ 0〜20・音量 0〜10、どれも 10 が ふつうで 省ける) `talk.wait()` `talk.state()` `talk.stop()`
  - タッチ: `touch.x()` `touch.y()` `touch.down()` `touch.count()` `touch.right()` (マウスの 右ボタン)
  - スマホの かたむき: `tilt.x()` `tilt.y()` (-90〜90 度)
  - 保存: `keep.save(番号, 数)` `keep.load(番号)`、なまえでも `keep.save("なまえ", 数)` `keep.load("なまえ")`
  - そのほか: `rumble(コマ数)` `menu(よこ, たて, "A,B,C")` `listen("はい,いいえ", 秒)` (秒は 省くと 10)
  - ずんだもん: `zunda(0)` 出さない・`zunda(1)` 声の ときだけ (はじめは これ)・`zunda(2)` いつも 出す。歌う・しゃべる あいだ、画面の 右下で 口と 手を うごかす

歌声は つくよみちゃんUTAU音源 (CV.夢前黎)、読み上げの 声は VOICEVOX:ずんだもん です (どちらも RE-8 の ページの 側で 使う もの。この リポジトリには 入って いません)。

## ライセンス

- この リポジトリの 自作の 部分: MIT License (`LICENSE`)
- `re8/jsnes.min.js`: JSNES (Apache License 2.0、`re8/jsnes-LICENSE.txt`)
- `re8/acorn.js`: acorn (MIT License、`re8/acorn-LICENSE.txt`)
- `re8/font8.js` の かなと 記号: 美咲ゴシック第2 (門真なむ 氏、美咲フォントの ライセンスに したがう)

## permitted/

全部の 一覧 (26 本) は [README.md](README.md) の permitted/ の 表に あります。下は その 一部 です。

| フォルダ | 中身 |
|---|---|
| `permitted/GhostsAndGraves/` | Ghosts And Graves。作者は [Anthony Bongers さん](https://bongers.ca/) ([GitHub](https://github.com/AnthonyBongers/GhostsAndGraves)、The Unlicense)。`original/` に 作者の 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり) の ROM と 作る スクリプト |
| `permitted/TwinDragons/` | Twin Dragons (試作版)。作者は Antonio Montes さん ([Garydos](https://github.com/Garydos/twin-dragons-nes)、zlib)。`original/` に 作者の 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり) |
| `permitted/Vaadivasal/` | Vaadivasal。作者は Dinesh Richard さん ([simulatedsphere.com](https://simulatedsphere.com)、[GitHub](https://github.com/DineshRichard/Vaadivasal-NES)、MIT)。`original/` に 作者の 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり) |
| `permitted/TableTennis/` | 8-Bit Table Tennis。作者は Michael Billington さん ([GitHub](https://github.com/mike42/8bit-table-tennis)、MIT)。`original/` に 作者の 元の ソースと ROM、`cpu/` に 1 人で 遊べる CPU 対戦の 改造版 (非公式、作者の 許可 あり) |
| `permitted/Dushlan/` | Dúshlán。作者は Peter McQuillan さん ([GitHub](https://github.com/soiaf/Dushlan)、BSD 3 条項)。`original/` に 作者の 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり) |
| `permitted/OpenNESPong/`・`OpenNESSnake/`・`OpenNESBreakout/` | openNES の 3 本。作者は Sebastian Dine さん ([GitHub](https://github.com/sebastiandine)、zlib)。`original/` に 作者の 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり)。ゲーム制作の ご依頼: retrogaming@sebastiandine.com |
| `permitted/Petris/` | Petris。作者は Mark T. Tomczak さん ([GitHub](https://github.com/fixermark/petris)、MIT)。`original/` に 元の ソースと ROM、`ja/` に 日本語版 (非公式、作者の 許可 あり) |
| `permitted/AirHockey/` | Air Hockey。作者は Brandon Thacker さん ([GitHub](https://github.com/BThacker/nes_air_hockey_public)、MIT)。`original/` と `ja/` (非公式、作者の 許可 あり) |
| `permitted/FINes/` | FINes。作者は Adam Gastineau さん ([GitHub](https://github.com/agg23/FINes)、MIT)。`original/` と `ja/` (非公式、作者の 許可 あり) |
| `permitted/Gruniozerca/` | Gruniożerca。作者は Łukasz Kur さん・Ryszard Brzukała さん ([GitHub](https://github.com/arhneu/gruniozerca)、Unlicense、音楽は Ozzed さん CC BY-SA 3.0)。`original/` と `ja/` (非公式、Arkadiusz Kamiński さんの 許可 あり) |
