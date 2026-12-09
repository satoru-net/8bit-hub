# Air Hockey — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) translation of the NES game **Air Hockey** by **Brandon Thacker**
(https://github.com/BThacker/nes_air_hockey_public, MIT license; music and sound effects by Grayson Solis).
This is an unofficial translation, made with the author's permission to translate and modify (by email, 2026-12-09); it is not affiliated with the author.
It also fixes a bug where the CPU opponent stops and the game cannot continue (see below).

Copyright (c) 2025 Brandon Thacker. See `LICENSE`.

- `original/` (not included here) holds the author's source at the latest commit (`42a70d5`) and the original ROM used on 8BIT-HUB (REV1A).
  The source builds `air_hockey_rev1A.nes` with NESFab 1.8; NESFab is not included, so a byte-for-byte rebuild was not checked.
- `ja/airhockey_ja.py` patches the original ROM into the Japanese one: `python3 ja/airhockey_ja.py ja/airhockey_ja.nes`.
  Menu text tables are rewritten in place with kana tiles (Misaki font, `ja/kana8.json`, in unused tiles);
  sprite messages (EXIT GAME → ゲームを やめる, REMATCH → もういちど, TRAP!! → はんそく!, GOAL!! → ゴール!!, REPLAY → リプレイ) keep the same sprite count; the RLZ title nametable gets
  「にほんごばん (ひこうしき)」 and is moved to free PRG space at $FE00. Apart from the CPU fix, gameplay is unchanged.
  EASY / NORMAL / HARD become かんたん / ふつう / むずかしい; the other menu changes are THEME → コート (ARCADE / SPACE / RETRO → アーケード / うちゅう / レトロ) and SKILL → つよさ.
  The logo, "© 2025 BLT GAMES", REV1A and simple English words (PLAYER, SCORE, GOALS, colors, PAUSED, GAME OVER, DEMO) are kept.
  The script also applies the CPU fix from `fix/`.
- Play it at https://8bit-hub.satoru.net/run/airhockey_ja .
- CPU fix (`fix/airhockey_fix.py`, output `fix/airhockey.nes`, an English ROM with only the fix):
  in one-player games (mostly NORMAL and HARD) the CPU could park at the left wall while the puck rested in the right half of its side, so the game never continued.
  This happens in the original ROM too. `predict_puck_position()` converts the puck x to SF (signed 8.8, −128 to 127.99) and calls `clamp_sf(x, 79, 177)`;
  for x ≥ 128 the value (and the bound 177) wraps negative, so the clamp always returns 79.
  The fix redirects the two `jsr $FC53` calls for that x clamp ($D4C5, $D510) to a 38-byte unsigned clamp with the same arguments at $FF20 (free PRG space).
  Nothing else is changed.

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573](https://github.com/BThacker/nes_air_hockey_public/tree/42a70d57a3e73a74aa127d424a8f7f91d03be573) (the version we used, 2026-08-28)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/BThacker/nes_air_hockey_public original
    git -C original checkout 42a70d57a3e73a74aa127d424a8f7f91d03be573

The original ROM (md5 `a54d650449a987f389cad8ac4da3c90e`) is not in that source. Save the one from the author's page or release as `original/airhockey.nes`.
