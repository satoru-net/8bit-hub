# Through Dimensions — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES action/puzzle game **Through Dimensions** (a Ludum Dare 48 entry) by **IGW Games (Sarah Parker)**
(https://github.com/potatolain/through-dimensions, MIT license).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
It is built from the corrected ROM the author sent on 2026-12-10 (with the fixed in-game attribution).

- `original/` (not included here) holds the author's source at the latest commit (`791489f`, "Fixing attribution") and the original ROM `throughdim.nes`
  (md5 `9f4f86de1ed667da37a108f791f29a5f`).
- `ja/throughdim_ja.py` patches the original ROM into the Japanese one: `python3 ja/throughdim_ja.py ja/throughdim_ja.nes`
  (output md5 `0c25e57521205fc8dc06368c89ac97f3`).
  The text screens are rebuilt from the source `.nam` files with kana (Misaki font, `ja/kana8.json`) drawn into free tiles of CHR banks 0 and $A,
  then RLE-compressed back in place. The title screen (which grows by 16 bytes with the added 「にほんごばん (ひこうしき)」 line) and the
  "where will this end" screen are placed in free space of the fixed bank ($F870–) and their two pointer bytes are updated.
  The original bytes of the latter are kept because the original sound driver reads them as data when the game moves to the ending.
  "- Paused -" is rewritten in place with the same length. Gameplay is unchanged.
- Kept in English: the title "Through Dimensions", the credits "@IGW Games" / "2021 @IGWGames", and the Ludum Dare lines.
- The HUD labels "Gems" / "Layer" are now 「ほうせき」 / 「レイヤー」. The two words shared the "e" tile ($EE), so the second letter of "Gems"
  now uses the unused tile $EA (one byte: lda #$EE → lda #$EA), and the glyphs are replaced in the 29 gameplay CHR banks.
- Play it at https://8bit-hub.satoru.net/run/throughdim_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478](https://github.com/potatolain/through-dimensions/tree/791489f0181d4309be1f5d68d4c41377b3292478) (the version we used, 2026-12-09)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/potatolain/through-dimensions original
    git -C original checkout 791489f0181d4309be1f5d68d4c41377b3292478

The original ROM (md5 `9f4f86de1ed667da37a108f791f29a5f`) is not in that source. Save the one from the author's page or release as `original/throughdim.nes`.
