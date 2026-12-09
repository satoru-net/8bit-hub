# 8-Bit Table Tennis — VS CPU version (unofficial mod, prototype)

日本語: [README.ja.md](README.ja.md)

> **All rights belong to the original author.** Even when a game's license already allows free use, 8BIT-HUB always asks the original author for permission first. If you use the game, follow the license its author chose ([`LICENSE`](LICENSE)).

An **unofficial mod** of the 2-player NES ping-pong game **8-Bit Table Tennis** that lets one person play against the CPU.
It is still a trial version.

- Original game: **8-Bit Table Tennis**, by **Michael Billington**
  - Source: https://github.com/mike42/8bit-table-tennis
  - License chosen by the author for the original game: MIT License (`LICENSE`). The licensing rights belong to the original author
- This mod was not made by the author. It is published with the permission of the author, Michael Billington (2026-12-09).
- Play it on 8BIT-HUB: https://8bit-hub.satoru.net/run/table_tennis_cpu (the original: https://8bit-hub.satoru.net/run/table_tennis)

## Original source

The author's original source is **not included here**. Please see the author's GitHub:

- [https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd](https://github.com/mike42/8bit-table-tennis/tree/21dae94d845ee527ebe40a42e41f8a0a0c8f25dd) (the version we used, 2026-07-12)

Where this README says [`original/`](original/), it means a local copy made like this:

    rm -r original      # it only holds a README
    git clone https://github.com/mike42/8bit-table-tennis original
    git -C original checkout 21dae94d845ee527ebe40a42e41f8a0a0c8f25dd

The original ROM (md5 `be098f06a6f4e428b7bcc06b077a6922`) is not in that source. Save the one from the author's page or release as `original/table_tennis.nes`.

## How to play

- On the title screen, choose with SELECT or the D-pad: `VS: < CPU EASY >` → `CPU NORMAL` → `CPU HARD` → `2 PLAYERS` (it wraps both ways; CPU NORMAL is the default). START begins the game
- Player 1 (left) is the same as the original: Up / Down to move, A to serve
- Against the CPU: the CPU moves player 2 (right). If you press anything on controller 2, that game becomes a 2-player game between people (back on the title, the CPU returns)
- 2 PLAYERS: the CPU does not move. It is the same 2-player game as the original (player 2 uses controller 2 and also serves with A)
- The name at the top right during play is "CPU" while the CPU is playing, and the original "PLAYER 2" in a 2-player game or after a person takes over
- The first to 11 points wins (as in the original)
- Sound (the original has none): a "pok" when the ball hits a paddle, a tick on the top and bottom walls, and a short 3-note jingle for each point (rising for player 1, falling for the right side). Background music repeats during play (not on the title screen)

## Music

**"In the Hall of the Mountain King" by Edvard Grieg** (from the incidental music for *Peer Gynt*, 1875).
The composer died in 1907, so the piece is in the **public domain**. It was rewritten as a short 16-bar loop for this version
(the melody is on pulse 1 and the bass on triangle; the sound effects use pulse 2 and noise, so they never cut the melody).

## Touch (phones and tablets, 8BIT-HUB only)

You can also play with your fingers, using the virtual parts of 8BIT-HUB (8bit-hub.satoru.net).

- On the title screen, a tap starts the game. Sliding a finger up or down chooses the opponent (one step per 24 dots)
- When a game starts, the screen is locked (for 1 player against the CPU, for 2 players side by side in 2 PLAYERS). The ✕ at the top right returns to the normal page. The lock ends when the game returns to the title
- The paddle on the side you touch moves toward the height of your finger at the normal speed (3 dots/frame). A tap serves (A)
- Against the CPU: the whole screen is player 1. The CPU keeps the right paddle
- 2 PLAYERS: the left half of the screen is player 1 and the right half is player 2. Both can touch at the same time
- Playing with a controller or keyboard works the same as before

| Level | Paddle speed | Delay | Starts to move | Aim error |
|---|---|---|---|---|
| EASY | 1 dot/frame | 16 frames | after the ball passes x 96 | ±16 dots |
| NORMAL | 1.375 dots/frame | 12 frames | x 128 | ±16 dots |
| HARD | 3 dots/frame (same as a person) | 3 frames | as soon as the ball comes toward it | -30 to +26 dots (mostly within ±16; about 2 times in 32 it is far off) |

A person's paddle moves at 3 dots/frame, and the ball at 2 dots/frame across and 1 dot/frame up or down.

EASY and NORMAL follow the height where the ball was a moment ago. HARD looks ahead: on the 3rd frame after the ball starts toward the CPU, it works out the height at which the ball will reach the right edge, including bounces off the top and bottom walls, and goes straight there to wait.

## Contents

| Path | What it is |
|---|---|
| [`original/`](original/) (only links to the author's pages here) | The author's original source (the latest commit on GitHub, `21dae94`, unmodified). Its license is `original/LICENSE` |
| `original/table_tennis.nes` (not here) | The original ROM (the same as release v1.0 on GitHub) |
| `cpu/table_tennis_cpu.nes` | The VS CPU version ROM |
| [`cpu/table_tennis_cpu.py`](cpu/table_tennis_cpu.py) | Script that makes the VS CPU version from the original ROM |

## How to build

```
python3 cpu/table_tennis_cpu.py cpu/table_tennis_cpu.nes
```

It adds a small amount of code to the original ROM (`original/table_tennis.nes`, md5 `be098f06a6f4e428b7bcc06b077a6922`).
The movement of the ball and the scoring are unchanged.

- The place in the game loop that reads controller 2 (`jsr gamepad_poll_player2`, $8212) is pointed at a new routine in free PRG space ($87A0–). If nothing is pressed on controller 2, the CPU moves the right paddle, and on the CPU's serve it waits a little and presses A
- The place on the title screen that reads controller 2 ($81C5) is also pointed at a new routine, which lets you choose the CPU level or 2 players and writes `VS: < CPU NORMAL >`
- The name on the right of the bar at the top during play (row 1, columns 24–31) is rewritten every frame as "     CPU" or "PLAYER 2" (CPU is right-aligned and the rest is blank)
- The characters ":", "<" and ">" are drawn into empty background tiles ($5D–$5F)
- A small sound driver and tables for the music and sound effects are added (1126 bytes). The game and title routines call it every frame
- Touch: the title and game routines read the virtual parts of 8BIT-HUB (table below). Arguments go to $4018 and $4019, the command to $401C, and the answer comes from $401D (low) and $401E (high)
- The new RAM is $0700–$074C (the original does not use it)

| Command ($401C) | What it does |
|---|---|
| 25 | Lock the screen (argument 0: no lock, 1: for 1 player, 2: for 2 players). Written when a game starts and when it returns to the title |
| 27, 28 | y of the finger on the left / right half (0–239), or -1 ($FFFF) if there is no finger |
| 29, 30 | Number of taps on the left / right half (goes back to 0 when read) |

On consoles without these parts (JSNES on other sites, other emulators, real hardware), writing to $4018–$401E does nothing, and reading gives 0 or meaningless values.
So until -1 ($FFFF) has come back once, the ROM assumes that the parts are missing and ignores fingers and taps. Values outside 0–239 also mean "no finger".
That is why it works exactly as before where the parts are missing.

## License

The original game is under the **MIT License** ([`LICENSE`](LICENSE), chosen by the author). All rights belong to the original author. If you use it, follow this license.
