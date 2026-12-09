# Fluffy Space Escape — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES puzzle game **Fluffy Space Escape** (Ludum Dare 40) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/ld40, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.

- `original/` (not included here) holds the author's source at the latest commit (`9023693`) plus the original ROM `fluffyspace.nes`
  (md5 `f24fb1ba0e886741f4a73276bfed5d1a`).
- `ja/fluffyspace_ja.py` patches the original ROM into the Japanese one: `python3 ja/fluffyspace_ja.py ja/fluffyspace_ja.nes`
  (output md5 `ad896b4315b60cd93fddb934d468bcd0`, reproducible).
  New strings go into free space in PRG bank 0 ($9E20–) and each put_str call is pointed at them (some also get a new column);
  boxed messages keep their original length so the frame drawn after them stays aligned.
  The title nametable is decoded, 「にほんごばん (ひこうしき)」 is added on row 25, and the re-encoded copy lives in free space in the fixed bank ($E200–).
  The in-game HUD labels become 「はやさ:」「ほうせき:」 by changing the tile immediates.
  Kana (Misaki font, `ja/kana8.json`) are drawn into CHR tiles that no screen, level or sprite uses, in both 4K halves.
- Kept in English: the game title, "A Ludum Dare 40 Game", the pause menu (Paused / Continue / Reset — easy words),
  the build date/number lines on the ending screen, and the event name "Ludum Dare 40". Gameplay is unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/fluffyspace_ja

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d](https://github.com/potatolain/ld40/tree/902369363a1f539f193f9f858297e7ec8616d21d) (the version we used, 2024-01-26)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/ld40 original
    git -C original checkout 902369363a1f539f193f9f858297e7ec8616d21d

The original ROM (md5 `f24fb1ba0e886741f4a73276bfed5d1a`) is not in that source. Save the one from the author's page or release as `original/fluffyspace.nes`.
