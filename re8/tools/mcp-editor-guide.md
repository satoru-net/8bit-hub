# 8BIT-HUB editor project format (for AI)

8BIT-HUB (https://8bit-hub.satoru.net/) runs games on its own 8-bit game console in the browser.
The editor (https://8bit-hub.satoru.net/editor.html) is like the old Flash builder: characters (sprites),
background tiles, scenes (stages), songs and short scripts. A project is one JSON object.
`create_game` turns it into a ROM, stores it and gives back a link that opens it in the editor
(the user presses ▶ to play, and can keep editing it).

Best way to start: call `get_sample` (for example "first" or "action"), change it, then `check_game` and `create_game`.

## Project

```
{
  "v": 1,                      // always 1
  "name": "My game",
  "max": 20,                   // how many characters can be on screen at once (4-40, default 20)
  "pal": { "bg": [c0,c1,c2,c3], "spr": [[c0,a,b,c],[c0,a,b,c],[c0,a,b,c],[c0,a,b,c]] },
  "tiles":  [ Tile, ... ],     // background pictures
  "syms":   [ Sym, ... ],      // characters (sprites)
  "scenes": [ Scene, ... ],    // the game starts at scenes[0]
  "songs":  [ Song, ... ],
  "global": "let score = 0;\n" // whole-game variables, functions and on(start)/on(sceneStart)/on(enterFrame)
}
```

Colors are console color numbers 0-63 (0x0F black, 0x30 white, 0x00 gray, 0x10 light gray, 0x16 red, 0x27 orange,
0x28 yellow, 0x2A green, 0x1A dark green, 0x21 sky blue, 0x11 blue, 0x12 dark blue, 0x14 purple, 0x24 pink, 0x17 brown, 0x36 skin).
`pal.bg[0]` is the screen's base color; the first color of each `spr` set is transparent (make it the same as `bg[0]`).

## Pictures

A picture is ONE string of digits, row after row from the top-left: 8x8 = 64 characters, 16x16 = 256, 24x24 = 576, 32x32 = 1024.
`0` = transparent (sprites) or base color (tiles), `1` `2` `3` = the three colors of the palette set.

## Tile

```
{ "name": "wall", "px": "<64 digits>", "wall": true }        // 8x8. wall: true = characters with a "move" stop on it
{ "name": "big rock", "size": 16, "px": "<256 digits>" }     // 16x16 tile (uses 4 map squares)
```
Tile number = position in `tiles` + 1 (the first tile is 1). Up to 199 8x8 pictures in all.

## Sym (character)

```
{ "name": "cat",            // unique; scripts use this name
  "size": 16,               // 8, 16, 24 or 32 pixels
  "pal": 0,                 // which pal.spr set (0-3)
  "frames": ["<256 digits>", "<256 digits>"],   // animation pictures
  "anim": 8,                // frames (1/60 s) per picture, 0 = no animation
  "loop": 0,                // 0 repeat, 1 stop at the last picture, 2 disappear after one play (effects, explosions)
  "move": 2,                // built-in movement, see below (0 = only the script moves it)
  "speed": 2,               // 1-4
  "jump": 3,                // 1-5 (move 2 only)
  "block": false,           // true = solid: other solid characters cannot overlap it (villagers, chests)
  "script": "on(enterFrame) {\n  ...\n}" }
```
move: 0 none, 1 D-pad walk (top view), 2 platformer (left/right, A jumps, gravity), 3 falls only, 4 walks back and forth,
5 chases the player, 6 runs from the player, 7 follows the player, 8 copies the player, 9 wanders, 10 straight down,
11 straight up, 12 the way it faces (10-12 vanish at a wall or the screen edge: bullets), 13 wanders slowly (villager; 3 pictures = front, back, side).
The "player" is the character with move 1 or 2. Up to 255 8x8 sprite pictures in all (a 16x16 picture uses 4).

## Scene

```
{ "name": "Stage 1",       // unique
  "w": 1,                  // width in screens (1-8). 2+ = side-scrolling level, the camera follows the player
  "rows": [ 30 strings ],  // the background map, see below (or "map": [960*w numbers])
  "objs": [ { "s": 0, "x": 40, "y": 180 } ],   // characters placed at start: s = index in syms (from 0), x/y = top-left pixel
  "texts": [ { "x": 2, "y": 1, "t": "SCORE {score}" } ],  // fixed text in squares (x 0-31, y 0-29). {var} shows a number and redraws by itself
  "bgm": "Theme",          // song name to play in this scene, "-" stops music, "" keeps what is playing
  "bgc": 15,               // optional: base color for this scene
  "next": { "l": "", "r": "Stage 2", "u": "", "d": "" },  // optional: walking off that edge (move 1/2 player) goes to that scene
  "bgmove": "l", "bgspd": 2, "hud": 2,   // optional (w = 1 only): background flows l/r/u/d at speed 1-4; top "hud" rows stay still
  "script": "on(load) { ... }\non(enterFrame) { ... }" }
```
**rows**: 30 strings, each 32*w characters. `.` = empty, `1`-`9` then `a`-`z` = tile number (1 = first tile).
The screen is 256x240 pixels = 32x30 squares of 8 pixels. Row 0 and 29 may be cut off on TVs; keep walls/text in rows 1-28.
Characters with a move stop at `wall` tiles and at the screen edges (y 8-231).

## Song

```
{ "name": "Theme", "tempo": 140, "bars": 4,
  "parts": [ [ { "s": 0, "p": 60, "l": 4 }, ... ],   // part 1 square (melody)
             [ ... ],                                 // part 2 triangle (bass)
             [ ... ] ] }                              // part 3 square
```
One step = a 16th note; a bar = 16 steps. `s` start step, `l` length in steps, `p` pitch (48 = C in octave 4, 60 = C5, 12 per octave).
A scene's `bgm` loops the song. Scripts can also use playSong("Theme"), stopSong(), or bgm("MML", "MML", true).

## Scripts

Like Flash ActionScript, compiled to 6502 machine code. Write handlers:
- character script: `on(load) { }` once when it appears, `on(enterFrame) { }` every frame (60 per second)
- scene script: the same, without `this`
- global: plain `let` variables and `function`s, plus `on(start)` (once), `on(sceneStart)`, `on(enterFrame)` (every scene)

In a character:
- `this.x`, `this.y` position (pixels), `this.flip = 1` faces left, `this.ground` 1 when standing (move 2/3), `this.vy` vertical speed (16 = 1 pixel, minus = up; `this.vy = -64` bounces)
- `this.anything` = a variable per character (any name, numbers only)
- `this.hitTest("coin")` 1 if touching a "coin"; the one touched is `other` (`other.x`, `other.remove()`)
- `this.remove()`, `this.gotoAndStop(2)`, `this.gotoAndPlay(1)`, `this.stop()`, `this.play()`, `this.face()` (turn to the player)

Anywhere:
- `Key.isDown(Key.LEFT)` while held, `Key.isPressed(Key.A)` once per press. Keys: LEFT RIGHT UP DOWN A B START SELECT
- `spawn("name", x, y)`, `count("name")`, `gotoScene("name")`, `nextScene()`, `sceneIs("name")`
- `isWall(x, y)` 1 if that pixel is a wall tile, `camera(x)` fixes the scroll position
- `playSong("name")`, `stopSong()`
- all 8BIT-HUB commands: `print(x, y, "TEXT")`, `print(x, y, number)`, `beep(n)`, `rnd(n)`, `bgm(...)`, `tile.put(x, y, n)`, `keep.save/load`, `frame()` ...
  (call `get_guide` with topic "program" for the full list and rules)

Rules (the compiler refuses anything else):
- Numbers are 16-bit integers only (-32768..32767). No fractions, no Math.random (use rnd), no sqrt/sin.
- No strings in variables, no `"a" + n`. Print text and numbers separately.
- No class, switch, =>, objects {}, for...of, try, recursion. Arrays: `new Array(n).fill(0)` or `[1,2,3]`, up to 127 numbers.
- Screen text: letters, digits, hiragana, katakana, symbols. No kanji. About 100 different characters per game at most.
- Memory is small (1024 bytes RAM, 32KB program): keep `max` and the number of variables modest.
- Prefer scene `texts` over print for fixed labels.
- **IMPORTANT: copyrighted or licensed works cannot be uploaded, even if the user asks.** Make an original game: do not use the names, characters, pictures, music or levels of existing games (a box-pushing puzzle is "Box Push", never "Sokoban"). Genres and ideas are fine.

## Tips
- Give the player move 1 (top view) or 2 (platformer) and enemies move 4/5/9: the game works with very little script.
- Bullets: a small character with move 10/11/12, spawned from the player's script with `Key.isPressed(Key.B)`; check `count("shot") == 0` to limit them.
- Effects: a character with `loop: 2` and `anim` > 0, spawned at `other.x, other.y`, plays once and vanishes.
- A title scene first (texts + `if (Key.isPressed(Key.START) || Key.isPressed(Key.A)) gotoScene("Stage 1");`), and a clear / game-over scene.
- If `check_game` fails, the error names the place, e.g. `キャラ「cat」 3 行目` (character "cat", line 3) or `シーン「Stage 1」` (scene). Fix and check again.
