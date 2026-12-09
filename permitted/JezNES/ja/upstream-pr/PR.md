# Pull request draft for boingoing/jeznes (NOT opened)

Base: `master` at 6554ee4 (v0.4.0-alpha). Apply with `git apply jeznes-japanese-build-option.patch`
(binary files included, made with `git diff --binary`).

---

## Title

Add a Japanese build option (JEZNES_JAPANESE)

## Description

Hi Taylor, thanks for saying you'd accept this. This adds an optional Japanese (kana) build.
The default build is unchanged: with the option off the ROM is byte-for-byte the same as before
(checked with cc65 from June 2023 via CMake).

**How to build**

- CMake: `cmake -DJEZNES_JAPANESE=ON <path>` then `make` → `jeznes_ja.nes`
- Windows: `compile.bat ja` → `build/jeznes_ja.nes`

**What changes in the Japanese build**

- `graphics/kana_ja.chr` (512 bytes): 32 kana glyphs placed in background tiles `0xc0`-`0xdf`,
  which are empty and unused in `graphics.chr`. `crt0.s` splices them in only when `JEZNES_JAPANESE` is defined.
- `src/screens/*.h`: each screen array has a `#ifdef JEZNES_JAPANESE` version with kana text.
  The same data is in `graphics/*_ja.nrle`. Text positions and the number fields (HUD, scores) are unchanged,
  so no game code changes.
- Simple English that Japanese players know stays as is: LEVEL, SCORE, GAME OVER, PAUSE!, 1 PLAYER / 2 PLAYERS,
  the logo and the copyright line.

| English | Japanese |
|---|---|
| CLEAR% | けした% |
| LIVES | のこり |
| TARGET | もくひょう |
| COMPLETE! | クリア! |
| LIFE BONUS | のこり ボーナス |
| CLEAR BONUS | けした ボーナス |
| CONTINUE | つづける |
| RETRY | もういちど |
| QUIT | やめる |
| (title, new line) | にほんごばん ("Japanese version") |

**Font**

The kana come from the Misaki font by Num Kadoma (https://littlelimit.net/misaki.htm), which is free to use,
modify and redistribute, including commercially. Credited in README.md.

**Testing**

Ran the default and Japanese builds side by side in an emulator with the same inputs (title, 1P/2P,
drawing lines, pause, level up, game over, retry/quit): all game RAM is identical; the only differences are
neslib's scratch pointer `TEMP` (the read-only data after the screens moved by a few bytes) and stale bytes below the stack.

---

## メモ (日本語)

- 上流に 出す ときは 「(ひこうしき)」を 外して、題の 画面は 「にほんごばん」 だけに した
  (上流に 入れば 作者の 版に なるため)。ほかの 文と タイルの 番号は 8BIT-HUB の 版と 同じ
- まだ PR は 出して いない
