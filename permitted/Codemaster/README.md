# Codemaster — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **The copyright belongs to the original author, who released this game under the GNU GPL v3.** The original source is on the author's GitHub (`LICENSE`). Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first.

A Japanese (kana) version of the NES code-breaking game **Codemaster** by **Daniel Vukelich**
(https://github.com/DanielVukelich/Codemaster-NES-homebrew, GNU GPL v3).
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
As the author asked, it follows the GPL: the original source is on the author's GitHub (exact commit linked below), and everything else needed to build the Japanese ROM is in this folder.

- `original/` (only a link to the author's pages here) is the upstream source at commit [`db5405b`](https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d) (2016-12-28, the latest).
  Its prebuilt ROM `Game/ROM/CodeMaster_Main.nes` is byte-identical to the one used on 8BIT-HUB (md5 `d13ce58d2b18b1fe2040658a80a9d436`).
- The modified form is `original/` + `ja/codemaster_ja.py` + `ja/kana8.json`. Build: `python3 ja/codemaster_ja.py ja/codemaster_ja.nes`
  (reproducible; output md5 `478266e3d662b31e35f25683ee7ca80d`).
- Every screen is a nametable copied from ROM, so the script only rewrites text tiles inside those nametables and draws kana
  (Misaki font) into tiles $C8– that are blank in both pattern tables and unused by any screen or sprite. No code bytes change.
- Rebuilding the upstream ROM needs ASM6 (`ASM6 CodeMaster_Main.asm ROM/CodeMaster.nes` in `Game/`). It was not available here,
  so a full rebuild was not tested; the CHR file and all five nametables were checked to match the shipped ROM byte for byte.
- "1PLAYER / 2PLAYER", "GAME OVER", "PRESS START" and the button labels stay in English (easy words), as do the logo, the credit and "©2013".
- Play it at https://8bit-hub.satoru.net/run/codemaster_ja .

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d](https://github.com/DanielVukelich/Codemaster-NES-homebrew/tree/db5405b2860af7f6238dca13f398c505f4a4529d) (the version we used, 2016-12-28)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/DanielVukelich/Codemaster-NES-homebrew original
    git -C original checkout db5405b2860af7f6238dca13f398c505f4a4529d

The original ROM is `Game/ROM/CodeMaster_Main.nes` in that source (md5 `d13ce58d2b18b1fe2040658a80a9d436`).

ROM files (`*.nes`) are not kept in this repository.
