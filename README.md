# 8BIT-HUB / RE-8

日本語: [README.ja.md](README.ja.md)

Source code of **RE-8**, the 8-bit game console that runs on [8BIT-HUB (8bit-hub.satoru.net)](https://8bit-hub.satoru.net/), and sample games that run on it.

> **The main repository is on gitcode**: https://git.satoru.net/8bit-hub/source/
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
| `permitted/` | Homebrew games by other authors, published with their permission. `ja/` holds the unofficial Japanese version we made. The authors' original source is not kept here: `original/` holds only a README that links to the author's GitHub and the exact version we used. The GPL games must come with their source when they are distributed, so for those `original/` holds the original source itself. Each folder has its own `LICENSE`. |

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

- **Parts newly made by us** (the site, the compiler, the samples and the tools): MIT License. We claim no rights beyond it, so use them freely (`LICENSE`). **This does not cover `permitted/`**
- `re8/jsnes.min.js`: JSNES (Apache License 2.0, `re8/jsnes-LICENSE.txt`)
- `re8/acorn.js`: acorn (MIT License, `re8/acorn-LICENSE.txt`)
- Kana and symbols in `re8/font8.js`: Misaki Gothic 2nd by Num Kadoma (under the Misaki font license)
- `permitted/`: **all rights, including the right to license, belong to the original authors.** This site only has permission to show and translate the games. They are not free to use as is: you must have the original author's permission (see [permitted/README.md](permitted/README.md) and each folder's `LICENSE`)

## permitted/

> **All rights in these games belong to their original authors.** 8BIT-HUB only has permission to show and translate them (and to modify some of them), and holds no licensing rights. They are not free to use as is: you must have the permission of the original author. The GPL games (`Annalog`, `Codemaster`, `LinearCollision`) must come with their source when they are distributed, so the original source is in `original/` and the source of the Japanese version is in `ja/` (`LinearCollision` has no Japanese version, so only `original/`). For these three, the GPL itself is the author's permission.

Every game here is published **with its author's permission**. The Japanese versions and mods are **unofficial** and were made by this site with the author's permission; they are not made or endorsed by the original authors.

| Folder | Game | Author | License of the original game (set by its author) | Link | JP | Mod |
|---|---|---|---|---|---|---|
| `GhostsAndGraves` | Ghosts And Graves | Anthony Bongers | Unlicense (public domain) | [source](https://github.com/AnthonyBongers/GhostsAndGraves), [site](https://bongers.ca/) | ✓ | – |
| `TwinDragons` | Twin Dragons (alpha) | Antonio Montes (Garydos) | zlib | [source](https://github.com/Garydos/twin-dragons-nes) | ✓ | – |
| `Vaadivasal` | Vaadivasal | Dinesh Richard | MIT | [source](https://github.com/DineshRichard/Vaadivasal-NES), [site](https://simulatedsphere.com) | ✓ | – |
| `TableTennis` | 8-Bit Table Tennis | Michael Billington | MIT | [source](https://github.com/mike42/8bit-table-tennis) | – | ✓ (CPU opponent) |
| `Dushlan` | Dúshlán | Peter McQuillan | BSD 3-Clause | [source](https://github.com/soiaf/Dushlan) | ✓ | – |
| `OpenNESPong` | Pong | Sebastian Dine | zlib | [source](https://github.com/sebastiandine/openNES-Pong) | ✓ | – |
| `OpenNESSnake` | Snake | Sebastian Dine | zlib | [source](https://github.com/sebastiandine/openNES-Snake) | ✓ | – |
| `OpenNESBreakout` | Breakout | Sebastian Dine | zlib | [source](https://github.com/sebastiandine/openNES-Breakout) | ✓ | – |
| `Petris` | Petris | Mark T. Tomczak | MIT | [source](https://github.com/fixermark/petris) | ✓ | – |
| `AirHockey` | Air Hockey | Brandon Thacker (music: Grayson Solis) | MIT | [source](https://github.com/BThacker/nes_air_hockey_public) | ✓ | ✓ (bug fix) |
| `FINes` | FINes | Adam Gastineau | MIT | [source](https://github.com/agg23/FINes) | ✓ | – |
| `Gruniozerca` | Gruniożerca | Łukasz Kur, Ryszard Brzukała (music: Ozzed, CC BY-SA 3.0) | Unlicense (public domain) | [source](https://github.com/arhneu/gruniozerca) | ✓ | – |
| `Annalog` | Annalog | Matthew D. Steele | GPL v3 | [source](https://github.com/mdsteele/annalog), [site](https://mdsteele.games/annalog/) | ✓ | – |
| `Codemaster` | Codemaster | Daniel Vukelich | GPL v3 | [source](https://github.com/DanielVukelich/Codemaster-NES-homebrew) | ✓ | – |
| `Waddles` | Waddles the Duck | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/waddles-the-duck/) | ✓ | – |
| `FluffySpaceEscape` | Fluffy Space Escape | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/ld40/) | ✓ | – |
| `DreamDogDilemma` | Dream Dog Dilemma | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/dream-dog-dilemma/) | ✓ | – |
| `FelineFloodFiasco` | Feline Flood Fiasco | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/feline-flood-fiasco/) | ✓ | – |
| `MissingLands` | Missing Lands | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/missing-lands/) | ✓ | – |
| `ThroughDimensions` | Through Dimensions | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/through-dimensions/) | ✓ | – |
| `ClosingIn` | Closing In: Barney's Daring Escape | IGW Games (Sarah Parker) | MIT | [site](https://igwgames.com/classic-gaming/daring-escape/) | ✓ | – |
| `Depths` | Depths | IGW Games (Sarah Parker) | MIT | [site](https://depths.nes.science) | ✓ | – |
| `JezNES` | JezNES | Taylor Woll | MIT | [source](https://github.com/boingoing/jeznes) | ✓ | – |
| `SnakeNES` | Snake NES | Mibi88 | BSD 3-Clause | [source](https://github.com/mibi88/snake_nes) | ✓ | – |
| `Rainfall` | Rainfall | Benjamin Bossa (music: Thomas Pons) | CC0 | [source](https://github.com/bbossa/rainfall_nes) | ✓ | – |
| `Protector` | Protector | Khopa | MIT | [source](https://github.com/Khopa/protector_ldjam46) | ✓ | – |
| `LinearCollision` | Linear Collision | Bryan McClain (ComprosoftCEO) | GPL v3 | [source](https://github.com/ComprosoftCEO/LinearCollision) | – | – |

