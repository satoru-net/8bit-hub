# Annalog — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **The copyright belongs to the original author, who released this game under the GNU GPL v3 or later.** The original source is on the author's GitHub (`LICENSE`). Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first.

A Japanese (kana) version of the NES action-puzzle game **Annalog** by **Matthew D. Steele**
(https://github.com/mdsteele/annalog, GNU GPL v3 or later).
It also adds a **settings menu** (せってい) to the title screen, which the original game does not have: menus/dialog and machine instruction names can each be set to Japanese or English.
This is an unofficial translation, made with the author's permission (by email, 2026-12-10); it is not affiliated with the author.
This Japanese version is also licensed under the **GPL v3 or later**, and the complete modified source is in this folder.

- `original/` (only a link to the author's pages here): the author's source at commit `d267768` (one commit after v1.0.0; only the Makefile differs), plus the original ROM
  `original/annalog.nes` (v1.0.0, md5 `d84005749c8c64650bdb21df8e7956ae`, the one used on 8BIT-HUB).
- `ja/source/`: the complete modified source of the Japanese version. `ja/annalog-ja.patch` is the full diff against `original/`.
- `ja/annalog_ja.nes`: the Japanese ROM, md5 `246c7f8d7eeabc7892d2527cfac36054`.
- Build (needs cc65 V2.19, make, gcc, python3): `python3 ja/annalog_ja.py ja/annalog_ja.nes`.
  It builds `original/` with `GIT_REV=v1.0.0` and checks that it matches the original ROM byte for byte, then builds `ja/source/`,
  checks the md5 above, and runs `build/ja_check.py` (all 495 messages in the ROM match the translation). Builds run in a temporary directory.
  Running `make` directly in `ja/source/` gives the same ROM (the revision string is fixed to `JA-EA54B28`, so git is not needed).
- What changed: all 495 dialog/sign/paper texts translated to kana; inside the dialog window the CHR08 bank ($80–$BF) is switched to a kana bank
  by the window IRQ and restored in NMI; the lowercase font tiles ($20–$39) and two spare terrain tiles ($1E, $1F) hold katakana, so on-screen
  English is uppercase; the text compressor uses $C0–$FC and $01–$1D as pair codes. Title menu, erase confirmation, prologue (English kept
  with Japanese below), pause screen labels and area names, console instruction names and the erase/debug menus are translated.
  Modified places are marked `(Japanese version)`. Game logic is unchanged.
- Settings (2026-12-12): the title menu has a settings screen (せってい) that switches menus and dialog
  (メニューや かいわ), and the machine instruction names (きかいの めいれい), between Japanese (にほんご) and the original English (えいご). The choice is kept in SRAM. The ROM is now 512K PRG + 256K CHR and
  holds the text four times (Japanese, English, and each of them with the other language for the instruction names); see `src/settings.asm` and `build/text2asm.py`.
- Kept in English: the logo, credits and names, ending stats, boss names, "SEVEN YEARS LATER...", the deliberately corrupted console text, register names.
- Play it at https://8bit-hub.satoru.net/run/annalog_ja .

Kana glyphs: [Misaki font](https://littlelimit.net/misaki.htm) by Num Kadoma.

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79](https://github.com/mdsteele/annalog/tree/d267768ec4e84bcd5d08e20168d6c0d8684c8c79) (the version we used)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mdsteele/annalog original
    git -C original checkout d267768ec4e84bcd5d08e20168d6c0d8684c8c79

The original ROM (md5 `d84005749c8c64650bdb21df8e7956ae`) is not in that source. Run `make GIT_REV=v1.0.0` in `original/` and copy `out/annalog.nes` to `original/annalog.nes`.

ROM files (`*.nes`) are not kept in this repository.
