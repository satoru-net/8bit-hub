# Dúshlán — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) translation of the NES falling-block puzzle **Dúshlán** by **Peter McQuillan**
(https://github.com/soiaf/Dushlan, BSD 3-Clause license; music and sounds by Teuthida; ggsound engine by Derek Andrews, The Unlicense).
This is an unofficial translation, made with the author's permission (by email, 2026-12-09); it is not affiliated with the author.

Copyright (c) 2016 Peter McQuillan. All rights reserved. See `LICENSE` for the redistribution conditions and disclaimer.
The name of the author is not used to endorse or promote this translation.

- `original/` (not included here) holds the author's source at the latest commit (`ff9f864`) and the original ROM.
- `ja/dushlan_ja.py` patches the original ROM into the Japanese one: `python3 ja/dushlan_ja.py ja/dushlan_ja.nes`.
  The text strings are rewritten in place as kana tile numbers (Misaki font, `ja/kana8.json`, in unused tiles);
  the SAVED/SCORE/GHOST/LINES/BOMBS/Off label tiles are redrawn in kana; HIGH/NEXT are changed in the RLE nametable;
  the YOU WIN block logo becomes block-drawn katakana (the GAME OVER logo stays in English) (drawn while the screen is off, then the same 10 frames are waited,
  so timing is unchanged); and a small routine in the free PRG space ($FE37–) writes 「にほんごばん (ひこうしき)」 on the title screen.
  Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/dushlan_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa](https://github.com/soiaf/Dushlan/tree/ff9f8646e3d968185942fe6c91bd7e9da574c7fa) (the version we used, 2017-03-22)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/soiaf/Dushlan original
    git -C original checkout ff9f8646e3d968185942fe6c91bd7e9da574c7fa

The original ROM is `dushlan.nes` in that source (md5 `562731c16429c8948fe4b40072db1903`).
