# 8BIT-HUB / RE-8

日本語: [README.ja.md](README.ja.md)

Source code of **RE-8**, the 8-bit game console that runs on [8BIT-HUB (8bit-hub.satoru.net)](https://8bit-hub.satoru.net/), and sample games that run on it.

> **The main repository is on gitcode**: https://git.satoru.net/emu-bit8-game/source/
> The GitHub repository (https://github.com/satoru-net/8bit-hub) is an automatic mirror of it.

RE-8 is an experiment: an 8-bit game console runs in an emulator inside the browser, and our own small OS runs on top of it.
You write programs in JavaScript (a limited subset), and the RE-8 compiler turns them into a 6502 machine-code ROM.
Programs always run inside the console. The page never runs your JavaScript directly.

## Folders

| Folder | Contents |
|---|---|
| `re8/` | The site itself, exactly as deployed on 8bit-hub.satoru.net |
| `samples/` | Source of our own sample games |
| `tools/` | A command-line tool to build the samples into ROMs |
| `permitted/` | Homebrew games by other authors, published with their permission. `original/` holds the author's source and ROM; `ja/` holds the unofficial Japanese version we made. Each folder has its own `LICENSE`. |

## re8/

| File | Contents |
|---|---|
| `index.html` | The page: game list, console screen and the code editor |
| `fcjs.js` | The compiler: JavaScript → 6502 assembly. The small OS (screen, sound, input) lives here too |
| `asm.js` | A two-pass 6502 assembler |
| `chip.js` | Virtual expansion chips wired to the free addresses $4018–$401E. The page handles singing, speech, touch, saving, rumble and voice input |
| `font8.js` | The 8×8 font (Latin letters from our virtual PC BIOS; kana and symbols from Misaki Gothic 2nd) |
| `fit.js` | Fits the screen nicely on phones |
| `run.cgi` | `/run/ID` pages (adds the game name and picture for social cards) |
| `admin.cgi`, `admin/` | Tracks author consent before a game is listed (behind a login). Only games whose authors agreed appear in the public list |
| `kana.cgi` | Turns kanji heard by voice input into hiragana |
| `acorn.js` | JavaScript parser (acorn, MIT) |
| `jsnes.min.js` | The console emulator (JSNES, Apache License 2.0) |

The game catalog, the consent records and other authors' ROMs for the site list are not included here.
The singing voice (`/utau.js` and so on), speech (`/voice.mp3`) and the Zundamon character art and animation (`/zunda.js`, `/live2d/zunda-*.png`; Live2D: Zundamon, illustration by Ahiru Sakamoto / modeling by Live2D Inc.) come from BASIC-HUB (basic.satoru.net) through the server. They are not in this repository.

## samples/

| File | Contents |
|---|---|
| `catch.js` | Star Catch (action): catch falling stars and dodge rocks |
| `lights.js` | Lights Out (puzzle): turn off all lights on a 5×5 board |
| `music.js` | Music Box: 3 classical pieces (public-domain melodies, 3-part arrangements by this site) |
| `song.js` | Star Lullaby: Tsukuyomi-chan sings with the "song chip" (music and lyrics by this site) |
| `quiz.js` | Talking Quiz: Zundamon reads the questions. Answer by menu, touch or voice; the best score is saved |
| `demo.js` | RE-8 demo: a port of the BASIC-HUB top-page demo |
| `gymno.js` | Gymnopédie No. 1 (Satie): a port of a BASIC-HUB work, arranged in 3 parts |
| `suzume.js` | Suzume no Gakkō: a port of a BASIC-HUB work. Tsukuyomi-chan sings with karaoke lyrics |

## How to run

In the browser:

1. Open https://8bit-hub.satoru.net/
2. Go to **+ Make**, and paste a file's contents
3. Press ▶ Run

Build a ROM from the command line (needs node):

    node tools/build.js quiz     # samples/quiz.js → samples/quiz.nes

The ROM you get is the same as the one served on the site.

## What you can use (short version)

- Integers (-32768 to 32767), `let` `if` `while` `for` `function`, arrays (up to 127 items)
- Screen: `tile.set` `tile.put` `sprite.set` `sprite.put` `sprite.hide` `scroll` `print` `palette.bg` `palette.sprite`
- Input: `stick(0)` `strig(0)` `pad()`; player 2 is `stick(1)` `strig(1)` `pad(1)`. Real gamepads work too (1st pad = player 1, 2nd = player 2)
- Sound: `bgm("MML", "MML", "MML")` `bgm.stop()` `beep(pitch)`
- Virtual chips (wired to the free addresses $4018–$401E; the page makes the voices and so on):
  - Singing: `sing.load("MML with lyrics")` `sing.state()` `sing.go()` `sing.stop()`
  - Speech: `talk("words", speed, pitch, volume)` (speed 1–30, pitch 0–20, volume 0–10; 10 is normal and they can be left out) `talk.wait()` `talk.state()` `talk.stop()`
  - Touch: `touch.x()` `touch.y()` `touch.down()` `touch.count()` `touch.right()` (right mouse button), `touch.lock(n)` (lock the page so the whole screen is a touch pad; phones only)
  - Phone tilt: `tilt.x()` `tilt.y()` (-90 to 90 degrees)
  - Saving: `keep.save(n, value)` `keep.load(n)`, or by name: `keep.save("name", value)` `keep.load("name")`
  - Others: `rumble(frames)` `menu(x, y, "A,B,C")` `listen("yes,no", seconds)` (seconds defaults to 10)
  - Zundamon: `zunda(0)` hidden, `zunda(1)` only while speaking (default), `zunda(2)` always. She moves her mouth and arms in the bottom-right while singing or talking

The singing voice is Tsukuyomi-chan UTAU (CV: Rei Yumesaki), and the speech voice is VOICEVOX: Zundamon. Both are used on the RE-8 page side and are not in this repository.

## License

- Our own code in this repository: MIT License (`LICENSE`)
- `re8/jsnes.min.js`: JSNES (Apache License 2.0, `re8/jsnes-LICENSE.txt`)
- `re8/acorn.js`: acorn (MIT License, `re8/acorn-LICENSE.txt`)
- Kana and symbols in `re8/font8.js`: Misaki Gothic 2nd by Num Kadoma (under the Misaki font license)
- `permitted/`: each game keeps its own license (see each folder's `LICENSE`)

## permitted/

Every game here is published **with its author's permission**. The Japanese versions and mods are **unofficial** and were made by this site with the author's permission; they are not made or endorsed by the original authors.

| Folder | Game | Author | License | Permitted | Link | Contents |
|---|---|---|---|---|---|---|
| `GhostsAndGraves` | Ghosts And Graves | Anthony Bongers | Unlicense (public domain) | 2026-12-09 | [source](https://github.com/AnthonyBongers/GhostsAndGraves), [site](https://bongers.ca/) | `original/` + `ja/`: unofficial Japanese version |
| `TwinDragons` | Twin Dragons (alpha) | Antonio Montes (Garydos) | zlib | 2026-12-09 | [source](https://github.com/Garydos/twin-dragons-nes) | `original/` + `ja/`: unofficial Japanese version |
| `Vaadivasal` | Vaadivasal | Dinesh Richard | MIT | 2026-12-09 | [source](https://github.com/DineshRichard/Vaadivasal-NES), [site](https://simulatedsphere.com) | `original/` + `ja/`: unofficial Japanese version |
| `TableTennis` | 8-Bit Table Tennis | Michael Billington | MIT | 2026-12-09 | [source](https://github.com/mike42/8bit-table-tennis) | `original/` + `cpu/`: a 1-player mod with a CPU opponent |
| `Dushlan` | Dúshlán | Peter McQuillan | BSD 3-Clause | 2026-12-09 | [source](https://github.com/soiaf/Dushlan) | `original/` + `ja/`: unofficial Japanese version |
| `OpenNESPong` | Pong | Sebastian Dine | zlib | 2026-12-09 | [source](https://github.com/sebastiandine/openNES-Pong) | `original/` + `ja/`: unofficial Japanese version |
| `OpenNESSnake` | Snake | Sebastian Dine | zlib | 2026-12-09 | [source](https://github.com/sebastiandine/openNES-Snake) | `original/` + `ja/`: unofficial Japanese version |
| `OpenNESBreakout` | Breakout | Sebastian Dine | zlib | 2026-12-09 | [source](https://github.com/sebastiandine/openNES-Breakout) | `original/` + `ja/`: unofficial Japanese version |
| `Petris` | Petris | Mark T. Tomczak | MIT | 2026-12-09 | [source](https://github.com/fixermark/petris) | `original/` + `ja/`: unofficial Japanese version |
| `AirHockey` | Air Hockey | Brandon Thacker (music: Grayson Solis) | MIT | 2026-12-09 | [source](https://github.com/BThacker/nes_air_hockey_public) | `original/` + `ja/`, plus `fix/`: a fix for a CPU freeze bug |
| `FINes` | FINes | Adam Gastineau | MIT | 2026-12-09 | [source](https://github.com/agg23/FINes) | `original/` + `ja/`: unofficial Japanese version |
| `Gruniozerca` | Gruniożerca | Łukasz Kur, Ryszard Brzukała (music: Ozzed, CC BY-SA 3.0) | Unlicense (public domain) | 2026-12-09 | [source](https://github.com/arhneu/gruniozerca) | `original/` + `ja/`: unofficial Japanese version |
| `Annalog` | Annalog | Matthew D. Steele | GPL v3 | 2026-12-09 | [source](https://github.com/mdsteele/annalog), [site](https://mdsteele.games/annalog/) | `original/` + `ja/`: unofficial Japanese version |
| `Codemaster` | Codemaster | Daniel Vukelich | GPL v3 | 2026-12-09 | [source](https://github.com/DanielVukelich/Codemaster-NES-homebrew) | `original/` + `ja/`: unofficial Japanese version |
| `Waddles` | Waddles the Duck | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/waddles-the-duck/) | `original/` + `ja/`: unofficial Japanese version |
| `FluffySpaceEscape` | Fluffy Space Escape | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/ld40/) | `original/` + `ja/`: unofficial Japanese version |
| `DreamDogDilemma` | Dream Dog Dilemma | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/dream-dog-dilemma/) | `original/` + `ja/`: unofficial Japanese version |
| `FelineFloodFiasco` | Feline Flood Fiasco | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/feline-flood-fiasco/) | `original/` + `ja/`: unofficial Japanese version |
| `MissingLands` | Missing Lands | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/missing-lands/) | `original/` + `ja/`: unofficial Japanese version |
| `ThroughDimensions` | Through Dimensions | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/through-dimensions/) | `original/` + `ja/`: unofficial Japanese version |
| `ClosingIn` | Closing In: Barney's Daring Escape | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://igwgames.com/classic-gaming/daring-escape/) | `original/` + `ja/`: unofficial Japanese version |
| `Depths` | Depths | IGW Games (Sarah Parker) | MIT | 2026-12-09 | [site](https://depths.nes.science) | `original/` + `ja/`: unofficial Japanese version |
| `JezNES` | JezNES | Taylor Woll | MIT | 2026-12-09 | [source](https://github.com/boingoing/jeznes) | `original/` + `ja/`: unofficial Japanese version |
| `SnakeNES` | Snake NES | Mibi88 | BSD 3-Clause | 2026-12-09 | [source](https://github.com/mibi88/snake_nes) | `original/` + `ja/`: unofficial Japanese version |
| `Rainfall` | Rainfall | Benjamin Bossa (music: Thomas Pons) | CC0 | 2026-12-09 | [source](https://github.com/bbossa/rainfall_nes) | `original/` + `ja/`: unofficial Japanese version |
| `LinearCollision` | Linear Collision | Bryan McClain (ComprosoftCEO) | GPL v3 | 2026-12-09 | [source](https://github.com/ComprosoftCEO/LinearCollision) | `original/` + `ja/`: unofficial Japanese version |

