# Vaadivasal (வாடிவாசல்) — Japanese version (unofficial translation)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

An **unofficial Japanese translation** of **Vaadivasal**, the Tamil NES game by **Dinesh Richard**
(https://github.com/DineshRichard/Vaadivasal-NES, https://simulatedsphere.com, MIT license).
The Tamil in-game text has been translated into Japanese kana. This is not an official release by the author;
it was made with the author's permission (by email, 2026-12-09).

- `original/` (not included here) holds the author's source at the latest commit (`8a1f6d9`) and the original ROM.
- `ja/vaadivasal_ja.py` patches the original ROM into the Japanese one: `python3 ja/vaadivasal_ja.py ja/vaadivasal_ja.nes`.
  It rewrites the Tamil text in the four uncompressed nametables (title, arena, defeat, victory) and draws the kana
  (Misaki font, `ja/kana8.json`) into the tiles that held the Tamil text plus unused tiles. The author's logo is kept,
  with a katakana reading below it, and the title screen shows 「にほんごばん (ひこうしき)」 ("Japanese version, unofficial").
  Gameplay is unchanged.
- Play it at https://8bit-hub.satoru.net/run/vaadivasal_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781](https://github.com/DineshRichard/Vaadivasal-NES/tree/8a1f6d9c91fb81b635ac30238291713635ed3781) (the version we used, 2026-10-06)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/DineshRichard/Vaadivasal-NES original
    git -C original checkout 8a1f6d9c91fb81b635ac30238291713635ed3781

The original ROM (md5 `1f1a6920a3e8484b2546fc18c7f6eaec`) is not in that source. Save the one from the author's page or release as `original/vaadivasal.nes`.
