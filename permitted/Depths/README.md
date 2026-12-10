# Depths — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **Depths** by **Sarah Parker** (IGW Games)
(https://depths.nes.science, source https://github.com/potatolain/depths, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
Content note: like the original, the game deals with passive suicidal ideation, and says so on its intro screen.

- `original/` (not included here) holds the author's source at the latest `release` commit (`301b3be`), plus the original ROM `depths.nes`
  (md5 `22346d1c733dd6ce1ea53a992a7aaa37`, the site's "Rom Download").
- `ja/depths_ja.py` patches the original ROM into the Japanese one: `python3 ja/depths_ja.py ja/depths_ja.nes`
  (reproducible, md5 `bf2a6d4d4bc1a572fe8c870200751867`). Only text data and CHR are changed, plus 12 immediate operands
  (tile numbers) in the HUD drawing code:
  - kana glyphs (Misaki font, `ja/kana8.json`) go into the 78 tiles of menu CHR banks 7/8 that neither the title art nor the final
    "Thank You" art uses (77 used);
  - dialog keeps the 30×3 box and the same page count per message; messages that do not fit in place move to free space in bank 4
    and the pointer table (in the DATA image in the fixed bank) is updated;
  - RLE screens are decoded, rewritten and re-encoded (all fit in place); game-over "fates" move to free space in bank 2;
  - the original initialises the sound driver at game over while bank 4 (dialog text) is mapped, so it reads text bytes at `$857A`
    as song data. Bank 4 `$8540–$863F` is left unchanged so sound state and RAM match the original;
  - the HUD labels "Stamina"/"Preservers" become スタミナ/うきわ: the kana go into blank tiles `$7C–$7F`/`$BC–$BE` of the gameplay
    CHR banks 5/6, and the `lda #`/`adc #` operands in `draw_hud` (bank 2 `$84B7`, `$84C1`, `$84D9–$8506`) point at them; the
    original letter tiles are untouched. Those tiles were chosen because the original sometimes reads `$2007` mid-render, and the
    byte at the PPU address of that moment ends up in the sound state; mid-render the PPU never points at these tiles (they sit at
    the "row 30–31" addresses), so sound and RAM still match. Changing other gameplay tiles made them drift in testing.
- Kept in English: the "Depths" logo/headers, URL, author name and copyright, "- Paused -", names of people and works, the US crisis line names and
  numbers, and the debug error screen.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/depths_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00](https://github.com/potatolain/depths/tree/301b3be4d9f681545907c0bae76916cde70afe00) (the version we used, 2024-02-08)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/depths original
    git -C original checkout 301b3be4d9f681545907c0bae76916cde70afe00

The original ROM (md5 `22346d1c733dd6ce1ea53a992a7aaa37`) is not in that source. Save the one from the author's page or release as `original/depths.nes`.
