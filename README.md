# emu-bit8-game

[RE-8 (emu.satoru.net)](https://emu.satoru.net/) で 動く、8 ビット ゲームの サンプルの ソースです。

RE-8 は、ブラウザの 中で 8 ビットの ゲーム機を エミュレータで 動かし、その 上で 自前の OS が 動く じっけんです。
ここの ソースは JavaScript (使える ものを しぼった もの) で 書いて あり、RE-8 の ページで 6502 の 機械語の ROM に 変換されて、ゲーム機の 中で 動きます。
ページで そのまま JavaScript を 動かす わけでは ありません。

## samples/

| ファイル | 中身 |
|---|---|
| `catch.js` | ほし キャッチ (アクション): おちて くる ほしを とり、いわを よける |
| `lights.js` | ぜんぶ けして (パズル): 5×5 の あかりを ぜんぶ 消す |
| `music.js` | おんがく ボックス (音楽だけ): クラシック 3 曲 (メロディは 著作権の 切れた 曲、3 パートの 編曲は この サイト) |
| `song.js` | ほしの こもりうた: 「うた チップ」で つくよみちゃんが 歌う (曲・歌詞とも 自作) |
| `quiz.js` | しゃべる クイズ: ずんだもんが もんだいを 読む。メニュー・タッチ・音声入力で こたえ、いちばん いい 点を 保存する |

## 動かしかた

1. https://emu.satoru.net/ を 開く
2. ≡ の メニューから プログラムの 画面に して、ファイルの 中身を はりつける
3. ▶ 実行

## 使える もの (かんたんに)

- 整数 (-32768〜32767)、`let` `if` `while` `for` `function`、配列 (127 個まで)
- 画面: `tile.set` `tile.put` `sprite.set` `sprite.put` `sprite.hide` `scroll` `print` `palette.bg` `palette.sprite`
- 入力: `stick(0)` `strig(0)` `pad()`
- 音: `bgm("MML", "MML", "MML")` `bgm.stop()` `beep(高さ)`
- 仮想の 部品 (ゲーム機の あいて いる 番地 $4018〜$401E に つないだ もの。声などは ページの 側が つくる):
  - うた: `sing.load("歌詞つきの MML")` `sing.state()` `sing.go()` `sing.stop()`
  - 読み上げ: `talk("ことば")` `talk.wait()` `talk.state()` `talk.stop()`
  - タッチ: `touch.x()` `touch.y()` `touch.down()` `touch.count()`
  - 保存: `keep.save(番号, 数)` `keep.load(番号)`
  - そのほか: `rumble(コマ数)` `menu(よこ, たて, "A,B,C")` `listen("はい,いいえ")`

歌声は つくよみちゃんUTAU音源 (CV.夢前黎)、読み上げの 声は VOICEVOX:ずんだもん です (どちらも RE-8 の ページの 側で 使う もの。この リポジトリには 入って いません)。

## ライセンス

MIT License (`LICENSE`)。
