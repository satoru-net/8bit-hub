# 8-Bit Table Tennis — VS CPU version (unofficial mod, prototype)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose (`LICENSE`).

An **unofficial** mod of the 2-player NES game **8-Bit Table Tennis** by **Michael Billington**
(https://github.com/mike42/8bit-table-tennis, MIT license) that lets one person play against the CPU.
It is not made by or affiliated with the author, and is published with the kind permission of the author, Michael Billington (2026-12-09).

- On the title screen, SELECT / Up / Down / Left / Right cycle `VS: < CPU EASY >`, `CPU NORMAL`, `CPU HARD`, `2 PLAYERS`
  (wraps both ways; default CPU NORMAL). START begins.
- Player 1 (left) plays as before. In the CPU modes the CPU moves player 2 (right) and serves after a short wait;
  pressing anything on controller 2 hands player 2 to a human for the rest of that game.
- In 2 PLAYERS the CPU is fully off: player 2 uses controller 2 exactly as in the original, including serving.
- Sound (the original has none): a short "pok" on pulse 2 when the ball hits a paddle, a noise tick on the top/bottom walls,
  and a 3-note jingle on pulse 2 for each point (rising for player 1, falling for the right side).
  BGM loops during play (not on the title): **In the Hall of the Mountain King** by **Edvard Grieg**, from *Peer Gynt* (1875),
  public domain (Grieg died in 1907), arranged as a 16-bar loop on pulse 1 (melody) and triangle (bass), so the sound effects never cut the melody.
  The tiny driver plus note/SFX tables take 1126 bytes; the whole patch (with touch) is $87A0–$90A9 (2314 bytes) and RAM $0700–$074C.
- The in-game header shows "CPU" (right-aligned, rest blanked) while the CPU plays, and the original "PLAYER 2" in 2P mode or after a takeover.
- Levels: EASY 1 px/frame, 16-frame lag, reacts after ball x ≥ 96; NORMAL 1.375 px/frame, 12 frames, x ≥ 128;
  both aim with a random ±16 px error and follow the (delayed) ball. HARD moves at 3 px/frame (same as a human) and predicts:
  3 frames after the ball starts heading toward it, it computes where the ball will reach the right edge (including wall bounces)
  and snaps there. Its aim error is picked from a 32-entry table: mostly within ±16 px, but 2 of 32 entries (+26, −30) are big enough to miss.
- Touch (phones and tablets, 8BIT-HUB only): uses the virtual parts of 8BIT-HUB (8bit-hub.satoru.net).
  On the title, a tap starts the game and sliding a finger up or down changes the choice (one step per 24 px).
  When a game starts the ROM asks the page to lock the screen (`touch.lock(1)` in the CPU modes, `touch.lock(2)` in 2 PLAYERS)
  and unlocks it on the title (`touch.lock(0)`); the ✕ at the top right also unlocks.
  The paddle on a finger's side moves toward the finger's height at normal paddle speed (3 px/frame), as if Up or Down were held; a tap is A (serve).
  In the CPU modes the whole screen is player 1 and right-side touches are ignored; in 2 PLAYERS the left half is player 1 and the right half is player 2, both at once.
  Ports: write the argument to `$4018`/`$4019` and the command to `$401C`, read the answer from `$401D`/`$401E`.
  Commands: 25 lock (0/1/2), 27/28 finger Y on the left/right half (0–239, or −1 = $FFFF for none), 29/30 taps on the left/right half since the last read.
  Without these ports (JSNES on other sites, other emulators, hardware) the writes do nothing and reads return 0 or open-bus junk,
  so the ROM ignores touch until it has read −1 at least once, and treats any Y outside 0–239 as no finger. Controller and keyboard play are unchanged.
- `original/` (not included here) holds the author's source at the latest commit (`21dae94`) and the original ROM (same as release v1.0).
- `cpu/table_tennis_cpu.py` patches the original ROM byte-for-byte into `cpu/table_tennis_cpu.nes`:
  it redirects the two `jsr gamepad_poll_player2` calls ($81C5 title, $8212 game) to new code at $87A0,
  adds `:` `<` `>` glyphs in unused background tiles $5D–$5F, and uses RAM $0700–$074C. Ball physics and scoring are unchanged.

Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/table_tennis, https://8bit-hub.satoru.net/run/table_tennis_cpu

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd](https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd) (the version we used, 2026-07-12)

Where this README says `original/`, it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mike42/8bit-table-tennis original
    git -C original checkout 21dae94d845ee527ebe40a42e41f8a0a0c8f25dd

The original ROM (md5 `be098f06a6f4e428b7bcc06b077a6922`) is not in that source. Save the one from the author's page or release as `original/table_tennis.nes`.
