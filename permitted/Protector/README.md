# Protector — Japanese version (unofficial)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

A Japanese (kana) version of the NES game **Protector** by **Khopa** (https://github.com/Khopa/protector_ldjam46, MIT), made with the author's permission (by email, 2026-12-11). It is an unofficial translation.

`ja/protector_ja.py` patches the original ROM (`original/protector.nes`): `python3 ja/protector_ja.py ja/protector_ja.nes`. Only text, text screens and unused background tiles change; gameplay is the same.
Play it at https://8bit-hub.satoru.net/run/protector_ja .

Kana glyphs: [Misaki font](https://littlelimit.net/misaki.htm) by Num Kadoma.

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/Khopa/protector_ldjam46/tree/983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7](https://github.com/Khopa/protector_ldjam46/tree/983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7) (the version we used, 2020-04-26)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/Khopa/protector_ldjam46 original
    git -C original checkout 983d6ce2163b2cda0406c6f4a58595e1e0eb6ad7

The original ROM is `protector.nes` in that source (md5 `12b27f817bdf937f79b662f14e048192`).
