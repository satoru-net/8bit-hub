# 8BIT-HUB / RE-8

English: [README.md](README.md)

[8BIT-HUB (8bit-hub.satoru.net)](https://8bit-hub.satoru.net/) の ゲーム機 RE-8 の ソースと、そこで 動く 8 ビット ゲームの サンプルです。

> **本体は gitcode** です: https://git.satoru.net/emu-bit8-game/source/
> GitHub ( https://github.com/satoru-net/8bit-hub ) は、自動で 同じ 中身に なる コピー です。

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
2. 「＋ 作る」を 開いて、ファイルの 中身を はりつける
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
  - タッチ: `touch.x()` `touch.y()` `touch.down()` `touch.count()` `touch.right()` (マウスの 右ボタン)、`touch.lock(n)` (スマホで ページを 止めて、画面 全体を タッチの 板に する)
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
- `permitted/`: それぞれの ゲームの ライセンス (各 フォルダの `LICENSE`)

## permitted/

ここの ゲームは どれも、**作者の 許可を もらって** のせて います。日本語版と 改造版は、作者の 許可を もらって この サイトが 作った **非公式** の もの です (元の 作者が 作った もの では ありません)。

| フォルダ | ゲーム | 作者 | ライセンス | 許可日 | リンク | 中身 |
|---|---|---|---|---|---|---|
| `GhostsAndGraves` | Ghosts And Graves | Anthony Bongers | Unlicense (パブリックドメイン) | 2026-12-09 | [ソース](https://github.com/AnthonyBongers/GhostsAndGraves), [サイト](https://bongers.ca/) | `original/` + `ja/`: 日本語版 (非公式) |
| `TwinDragons` | Twin Dragons (α版) | Antonio Montes (Garydos) | zlib | 2026-12-09 | [ソース](https://github.com/Garydos/twin-dragons-nes) | `original/` + `ja/`: 日本語版 (非公式) |
| `Vaadivasal` | Vaadivasal | Dinesh Richard | MIT | 2026-12-09 | [ソース](https://github.com/DineshRichard/Vaadivasal-NES), [サイト](https://simulatedsphere.com) | `original/` + `ja/`: 日本語版 (非公式) |
| `TableTennis` | 8-Bit Table Tennis | Michael Billington | MIT | 2026-12-09 | [ソース](https://github.com/mike42/8bit-table-tennis) | `original/` + `cpu/`: 1 人で 遊べる CPU 対戦の 改造版 (非公式) |
| `Dushlan` | Dúshlán | Peter McQuillan | BSD 3-Clause | 2026-12-09 | [ソース](https://github.com/soiaf/Dushlan) | `original/` + `ja/`: 日本語版 (非公式) |
| `OpenNESPong` | Pong | Sebastian Dine | zlib | 2026-12-09 | [ソース](https://github.com/sebastiandine/openNES-Pong) | `original/` + `ja/`: 日本語版 (非公式) |
| `OpenNESSnake` | Snake | Sebastian Dine | zlib | 2026-12-09 | [ソース](https://github.com/sebastiandine/openNES-Snake) | `original/` + `ja/`: 日本語版 (非公式) |
| `OpenNESBreakout` | Breakout | Sebastian Dine | zlib | 2026-12-09 | [ソース](https://github.com/sebastiandine/openNES-Breakout) | `original/` + `ja/`: 日本語版 (非公式) |
| `Petris` | Petris | Mark T. Tomczak | MIT | 2026-12-09 | [ソース](https://github.com/fixermark/petris) | `original/` + `ja/`: 日本語版 (非公式) |
| `AirHockey` | Air Hockey | Brandon Thacker (音楽: Grayson Solis) | MIT | 2026-12-09 | [ソース](https://github.com/BThacker/nes_air_hockey_public) | `original/` + `ja/` と `fix/`: CPU が 止まる バグの 直し |
| `FINes` | FINes | Adam Gastineau | MIT | 2026-12-09 | [ソース](https://github.com/agg23/FINes) | `original/` + `ja/`: 日本語版 (非公式) |
| `Gruniozerca` | Gruniożerca | Łukasz Kur, Ryszard Brzukała (音楽: Ozzed, CC BY-SA 3.0) | Unlicense (パブリックドメイン) | 2026-12-09 | [ソース](https://github.com/arhneu/gruniozerca) | `original/` + `ja/`: 日本語版 (非公式) |
| `Annalog` | Annalog | Matthew D. Steele | GPL v3 | 2026-12-09 | [ソース](https://github.com/mdsteele/annalog), [サイト](https://mdsteele.games/annalog/) | `original/` + `ja/`: 日本語版 (非公式) |
| `Codemaster` | Codemaster | Daniel Vukelich | GPL v3 | 2026-12-09 | [ソース](https://github.com/DanielVukelich/Codemaster-NES-homebrew) | `original/` + `ja/`: 日本語版 (非公式) |
| `Waddles` | Waddles the Duck | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/waddles-the-duck/) | `original/` + `ja/`: 日本語版 (非公式) |
| `FluffySpaceEscape` | Fluffy Space Escape | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/ld40/) | `original/` + `ja/`: 日本語版 (非公式) |
| `DreamDogDilemma` | Dream Dog Dilemma | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/dream-dog-dilemma/) | `original/` + `ja/`: 日本語版 (非公式) |
| `FelineFloodFiasco` | Feline Flood Fiasco | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/feline-flood-fiasco/) | `original/` + `ja/`: 日本語版 (非公式) |
| `MissingLands` | Missing Lands | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/missing-lands/) | `original/` + `ja/`: 日本語版 (非公式) |
| `ThroughDimensions` | Through Dimensions | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/through-dimensions/) | `original/` + `ja/`: 日本語版 (非公式) |
| `ClosingIn` | Closing In: Barney's Daring Escape | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://igwgames.com/classic-gaming/daring-escape/) | `original/` + `ja/`: 日本語版 (非公式) |
| `Depths` | Depths | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [サイト](https://depths.nes.science) | `original/` + `ja/`: 日本語版 (非公式) |
| `JezNES` | JezNES | Taylor Woll | MIT | 2026-12-09 | [ソース](https://github.com/boingoing/jeznes) | `original/` + `ja/`: 日本語版 (非公式) |
| `SnakeNES` | Snake NES | Mibi88 | BSD 3-Clause | 2026-12-09 | [ソース](https://github.com/mibi88/snake_nes) | `original/` + `ja/`: 日本語版 (非公式) |
| `Rainfall` | Rainfall | Benjamin Bossa (音楽: Thomas Pons) | CC0 | 2026-12-09 | [ソース](https://github.com/bbossa/rainfall_nes) | `original/` + `ja/`: 日本語版 (非公式) |
| `LinearCollision` | Linear Collision | Bryan McClain (ComprosoftCEO) | GPL v3 | 2026-12-09 | [ソース](https://github.com/ComprosoftCEO/LinearCollision) | `original/` + `ja/`: 日本語版 (非公式) |
