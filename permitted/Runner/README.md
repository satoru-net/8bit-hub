# ZorchenRunner 日本語版 (非公式)

NES の ゲーム **ZorchenRunner** (runner.nes) に、かなの 日本語を 足した 版です。

- 元の ゲーム: **ZorchenRunner** — 作者 **Zorchenhimer (Nick)** さん
  - ソース: https://github.com/zorchenhimer/nes-runner
  - ライセンス: MIT ライセンス (`LICENSE`)
- この 日本語版は、作者から メールで 翻訳の 許可を もらって 作りました。元の 作者とは 関係の ない、非公式の 訳です。

## 中身

| 場所 | 何か |
|---|---|
| `original/` | 作者の 元の ソース (GitHub の タグ `v1`、コミット `47537be`「Final names added to the list」を そのまま) |
| `original/runner.nes` | 元の ROM (8BIT-HUB で 使って いる もの)。`v1` の ソースを ビルドすると この ROM と 1 バイトも ちがわない |
| `ja/runner_ja.nes` | 日本語版の ROM |
| `ja/runner_ja.py` | 元の ROM から 日本語版を 作る スクリプト (訳した 文も ぜんぶ この 中) |
| `ja/kana8.json` | かなの 字形 (8×8)。かなと 記号は 美咲ゴシック第2 (門真なむ氏) |

GitHub の いちばん 新しい コミット (`e6b5fe2`、2020-04-29) は `v1` の あとに 直しが 入って いて、サイトの ROM とは ちがいます。
`LICENSE` は 元の ROM と いっしょに くばられて いる MIT ライセンスの 文 (GitHub の `LICENSE.md` と 同じ 文) です。

## 作り方

```
python3 ja/runner_ja.py
```

元の ROM (`original/runner.nes`、md5 `1b208eb0cd261f343aedb36210a54c6a`、MMC1、PRG 64K / CHR 16K) から `ja/runner_ja.nes` を 作ります。
何度 作っても 同じ ROM に なります (md5 `dbafa6c0f9fef4ab69ede0fb9d87a47f`)。

- この ゲームの 文字は ほとんど 「絵」 です。CHR の タイルに 字の 列が 描いて あり、コードは その タイルを 順に ならべる だけ。
  だから 字の 列の タイルを かなの 絵に 描きかえます。タイル番号も 長さも 元の まま なので、コードは 変えません
- ハイスコア画面の 見出しの 列の さいごの タイル (HUD の 「Score」 の S。元の ROM では 見出しの よこに 「S」 が 出て いた) を 空白に する (1 バイト)
- 題の 画面に 「にほんごばん (ひこうしき)」 を 足す: 空いた タイル 14 まいに 字を 置き、題の 画面を 0 で うめる ループ ($C186) を、
  同じ 数 (576 回) 書いて、19 行めの 14 か所だけ その タイルを 書く ルーチン (固定バンクの 空き `$F700〜`) に おきかえる。
  ゲームオーバーから 題に もどる ときは、この 初期化の すぐ あとに 音の ドライバが 動くので、サイクル数を 元と ぴったり 同じ (2397) に して あります。
  書く 量が ふえると 音の レジスタを 書く 時刻が ずれて、波形が 少し かわって しまうため
- ゲームの 動き・音・乱数 (シード)・セーブは 変えて いません。JSNES で 元の ROM と 同じ 入力を あたえ、毎フレームの RAM (セーブの RAM も)・音が 同じ ことを たしかめました (15000 フレームの ランダム入力 3 本 ほか)

英語の まま の もの: ロゴ 「ZorchenRunner」、「Score」、「Game Over」、クレジットの 「Twitch.tv/ Zorchenhimer」 と 人の 名前、
シード入力画面 (もともと 文字が ない。アイコンと 数字だけ)。

## 訳した 文

| 元 | 日本語 |
|---|---|
| Start Game | スタート |
| Enter Seed | シードを いれる |
| High Scores (メニュー と ハイスコア画面) | ハイスコア |
| Credits | クレジット |
| (足した 文) | にほんごばん (ひこうしき) |
| Level Seed | コースの シード |
| Paused | ポーズ |
| Press Start | スタートを おしてね |
| Select to Retry | セレクトで リトライ |
| Player, garbage can, / and truck sprites by | プレイヤー、ゴミばこ、/ トラックの え |
| Music by | おんがく |

## ライセンス

元の ゲームと 同じ **MIT ライセンス** です (`LICENSE`)。この 日本語版の スクリプトも 同じ MIT ライセンスです。
かなの 字形は 美咲フォント (門真なむ氏、https://littlelimit.net/misaki.htm) の 決まりに したがいます。

---

# ZorchenRunner — Japanese version (unofficial)

A Japanese (kana) version of the NES game **ZorchenRunner** (runner.nes) by **Zorchenhimer (Nick)**
(source https://github.com/zorchenhimer/nes-runner, MIT license, see `LICENSE`).
This is an unofficial translation, made with the author's permission (by email); it is not affiliated with the author.

- `original/` holds the author's source at tag `v1` (commit `47537be`, "Final names added to the list"), plus the original ROM
  `runner.nes` (md5 `1b208eb0cd261f343aedb36210a54c6a`, the ROM used on 8BIT-HUB). Building `v1` reproduces this ROM byte for byte;
  the latest commit `e6b5fe2` (2020-04-29) has later fixes and does not match it.
- `ja/runner_ja.py` patches the original ROM into `ja/runner_ja.nes` (reproducible, md5 `dbafa6c0f9fef4ab69ede0fb9d87a47f`):
  - nearly all text in this game is pre-drawn in CHR as strips of tiles that the code lays out in order; those strips are redrawn
    with kana (Misaki font, `ja/kana8.json`), keeping the same tile numbers and lengths, so no code changes are needed for them;
  - the high-score header row loses its stray 10th tile (`$39`, the "S" of the HUD's "Score", shown after "High Scores" in the original);
  - "にほんごばん (ひこうしき)" ("Japanese version (unofficial)") is added under the logo: 14 glyphs go into blank tiles `$B0–$BD`,
    and the loop at `$C186` that clears rows 12–29 of the title nametable is replaced by a routine in free fixed-bank space (`$F700`)
    that does the same 576 writes but writes those tiles on row 19, in exactly the same number of cycles (2397). This matters because
    when returning to the title from game over, title init runs inside the NMI right before the sound driver; extra cycles there would
    shift the APU register writes and change the waveform phase.
  - Gameplay, sound, RNG/seeds and saving are unchanged: with JSNES and identical inputs, per-frame RAM (including save RAM) and audio
    hashes match the original (three 15000-frame random-input runs and scripted runs through every screen).
- Kept in English: the "ZorchenRunner" logo, "Score", "Game Over", the "Twitch.tv/ Zorchenhimer" credit and people's names; the seed
  entry screen has no text.

## Freeze fix (`fix/`)

Fix for the report "while jumping, partway through, it glitches".

- Symptom: starting a game from the title screen, the picture freezes at frame 504 of play (~8.4 s; music keeps
  playing, the score rows vanish and the street shifts). Same frame every time, whatever the input; players are
  usually mid-jump, hence the report. Also visible before that: the right half of the skyline is black and the first
  screen of the street has a 4-tile black "hole" (neither is real art). Games started with Select (retry) are fine.
- Cause: not a game bug as such, but the game combined with the site's emulator (JSNES). The title-to-game transition
  (`title_trans.asm`) draws nametable B (skyline, the first two street columns, attributes) at `$2800` under horizontal
  mirroring, then switches to vertical mirroring and uses it as `$2400`. On hardware that is the same CIRAM; JSNES keeps
  the two views in separate memory (`vramMem[$2800]` vs `vramMem[$2400]`) and does not move data when mirroring changes,
  so B is empty in game. Once the skyline has scrolled 168 px there is no background under sprite 0, and
  `WaitSpriteZero` waits forever for the sprite-0 hit.
- The author's later commits (`38187b9` fire sprite scroll, `e6b5fe2` skyline scroll while paused) are unrelated; a build
  of `e6b5fe2` freezes at the same frame in JSNES. So this is our own fix.
- Fix (`fix/runner_fix.py`, ROM patch): during the last transition phase (~34 NMIs where the screen only scrolls), each
  NMI copies 32 bytes: read from `$2800` (horizontal), switch to vertical, write the same bytes to `$2400`, switch back;
  32 NMIs copy the whole 1 KB. On hardware this rewrites CIRAM B with its own contents. `NMISubHandlers[8]` (`$C7AA`)
  points to the new NMI routine, and `Title_GameTrans`'s `jsr LoadFrameSubPointer` (`$C535`) goes through a tiny routine
  that zeroes the counter. 154 bytes of new code at `$FE00` in free fixed-bank space (clear of the Japanese patch at
  `$F700–$FA7B`); scratch RAM `$0700–$0720` (unused by the game).
- Build: `python3 fix/runner_fix.py` writes `fix/runner_fix.nes` (English, md5 `5b135b60b38b65ed446a0569dc035421`) and
  `fix/runner_ja_fix.nes` (the same patch on `ja/runner_ja.nes`, md5 `59d6cb65d1a03e370b45e6a86e2612e4`).
- Verified with JSNES: no freeze; skyline and street correct. The fixed ROM on JSNES renders every frame identically to
  the original ROM on a JSNES patched to keep nametable B across mirroring changes (i.e. hardware behaviour), over four
  input runs of 3000–15000 frames, English and Japanese; game RAM matches too (only the new counter, stack leftovers
  and the NMI pointer differ). `fix/before_after.png`: before (top row) and after.
- Caveat: during those 32 transition frames the NMI runs ~1200 cycles longer, so the sound driver writes the APU a bit
  later in each of them. Notes and timing are the same but waveform phases shift, so audio hashes no longer match the
  original (inaudible). Whether a pre-existing one-frame lag right at game start (a heavy first frame) happens can also
  change with the cycle shift.
