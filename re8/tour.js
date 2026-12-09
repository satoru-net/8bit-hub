/* RE-8 の 入門ツアー (BASIC-HUB の tour.js と 同じ 形)。キャラクターが 作る 画面の 上で 1 歩ずつ 案内する。
   書く → ▶ 実行 → 画面で 見る。コースは 2 つ: basic (はじめて)、game (ゲームを 1 つ 作る)。
   index.html の tab()・edSub()・#src・#go2 を 使う。せりふは 英語の ときは en を 出す */
(() => {
  'use strict';
  const EN = window.LANG === 'en';
  const F = [["................","GGG....G.....GGG",".GGG..GG....GGG.","..GGGGGGGGGGGG..","...GGGGGGGGGG...","...GGGGGGGGGG...","...GGWWWWWWGG...","...GW#WWWW#WG...","...GW#WWWW#WG...","...GPWW##WWPG...","...GGWWWWWWGG...","...G..WWWW..G...","...WWWGGGGWWW...","...W.WWGGWW.W...",".....WWWWWW.....",".....GGGGGG.....","......#..#......",".....##..##....."],["................","GG....G.....GGG.","GGG..GG....GGG..",".GGGGGGGGGGGG...","..GGGGGGGGGG....","..GGGGGGGGGG....","..GGWWWWWWGG....","..GW#WWWW#WG....","..GW#WWWW#WG....","..GPWW##WWPG....",".WGGWWWWWWGG....",".WG..WWWW..G....",".W.WWGGGGWW.....","..W.WWGGWW.W....","....WWWWWW..W...","....GGGGGG......","....#...#.......","...##....##....."],["GGG....G.....GGG",".GGG..GG....GGG.","..GGGGGGGGGGGG..","...GGGGGGGGGG...","...GGGGGGGGGG...","...GGWWWWWWGG...","...GW#WWWW#WG...","...GW#WWWW#WG...",".W.GPWW##WWPG.W.","..WGGWWWWWWGGW..","..WG..WWWW..GW..","....WWGGGGWW....",".....WWGGWW.....",".....WWWWWW.....",".....GGGGGG.....",".....#....#.....","....##....##....","................"],["................",".GGG....G.....GG","..GGG..GG....GGG","...GGGGGGGGGGGG.","....GGGGGGGGGG..","....GGGGGGGGGG..","....GGWWWWWWGG..","....GW#WWWW#WG..","....GW#WWWW#WG..","....GPWW##WWPG..","....GGWWWWWWGGW.","....G..WWWW..GW.",".....WWGGGGWW.W.","....W.WWGGWW.W..","...W..WWWWWW....","......GGGGGG....",".......#...#....",".....##....##..."],["................","................","................","GGG....G.....GGG",".GGG..GG....GGG.","..GGGGGGGGGGGG..","...GGGGGGGGGG...","...GGGGGGGGGG...","...GGWWWWWWGG...","...GW#WWWW#WG...","...GW#WWWW#WG...","...GPWW##WWPG...","...GGWWWWWWGG...","...G..WWWW..G...","W..WWWGGGGWWW..W",".WW.WWGGGGWW.WW.",".....GGGGGG.....","....##....##...."],["................","GGG....G.....GGG",".GGG..GG....GGG.","..GGGGGGGGGGGG..","...GGGGGGGGGG...","...GGGGGGGGGG...","...GGWWWWWWGG...","...GW#WWWW#WG...","...GW#WWWW#WG.W.","...GPWW##WWPG.W.","...GGWWWWWWGG.W.","...G..WWWW..GW..","...WWWGGGGWW....","...W.WWGGWW.....",".....WWWWWW.....",".....GGGGGG.....","......#..#......",".....##..##....."]];
  const COL = { '#': '#000', P: '#ff8ab4', W: '#fff', G: '#3cc85a' };
  const PIC = `sprite.set(1, ["00111100","01111110","11211211","11111111",
                 "11111111","11011011","01100110","00111100"]);`;
  const B1 = `print(10, 12, "HELLO RE-8");`;
  const B2 = B1 + `
  tile.set(1, ["22222222","21212121","11111111","11111111",
               "11011111","11111111","11111011","11111111"]);
  for (let i = 0; i < 32; i++) {
    tile.put(i, 26, 1);
  }`;
  const B3 = PIC + `
  let x = 120;
  while (true) {
    if (stick(0) === 3) x += 2;
    if (stick(0) === 7) x -= 2;
    sprite.put(0, 1, x, 190, 0);
    vsync();
  }`;
  const B4 = PIC + `
  let x = 120;
  while (true) {
    if (stick(0) === 3) x += 2;
    if (stick(0) === 7) x -= 2;
    if (strig(0)) beep(100);
    sprite.put(0, 1, x, 190, 0);
    vsync();
  }`;
  // ゲーム コース: ほし ひろい
  const G0 = PIC + `
  let x = 120;
  while (true) {
    if (stick(0) === 3) x += 3;
    if (stick(0) === 7) x -= 3;
    if (x < 8) x = 8;
    if (x > 240) x = 240;
    sprite.put(0, 1, x, 200, 0);
    vsync();
  }`;
  const STAR = `
  sprite.set(2, ["00033000","00033000","33333333","03333330",
                 "00333300","03300330","33000033","00000000"]);`;
  const G1 = PIC + STAR + `
  let x = 120, sx = 100, sy = 0;
  while (true) {
    if (stick(0) === 3) x += 3;
    if (stick(0) === 7) x -= 3;
    if (x < 8) x = 8;
    if (x > 240) x = 240;
    sy += 2;
    if (sy > 230) { sy = 0; sx = 8 + rnd(232); }
    sprite.put(0, 1, x, 200, 0);
    sprite.put(1, 2, sx, sy, 1);
    vsync();
  }`;
  const G2 = PIC + STAR + `
  let x = 120, sx = 100, sy = 0, score = 0;
  print(1, 1, "SCORE");
  while (true) {
    if (stick(0) === 3) x += 3;
    if (stick(0) === 7) x -= 3;
    if (x < 8) x = 8;
    if (x > 240) x = 240;
    sy += 2;
    if (sy > 230) { sy = 0; sx = 8 + rnd(232); }
    if (Math.abs(sx - x) < 10 && Math.abs(sy - 200) < 10) {
      score++;
      beep(80);
      print(7, 1, score);
      sy = 0; sx = 8 + rnd(232);
    }
    sprite.put(0, 1, x, 200, 0);
    sprite.put(1, 2, sx, sy, 1);
    vsync();
  }`;
  const G3 = G2.replace(`print(1, 1, "SCORE");`, `print(1, 1, "SCORE");
  bgm("T140L8O5CEGEC4G4 FAGF E4C4", "T140L4O3CGFC");`);
  const G4 = PIC + STAR + `
  let x = 120, sx = 100, sy = 0, score = 0, miss = 0;
  print(1, 1, "SCORE");
  bgm("T140L8O5CEGEC4G4 FAGF E4C4", "T140L4O3CGFC");
  while (true) {
    if (miss === 3) {
      print(11, 14, "GAME OVER");
      bgm.stop();
      while (!strig(0)) vsync();
      print(11, 14, "         ");
      score = 0; miss = 0;
      print(7, 1, "     ");
      bgm("T140L8O5CEGEC4G4 FAGF E4C4", "T140L4O3CGFC");
    }
    if (stick(0) === 3) x += 3;
    if (stick(0) === 7) x -= 3;
    if (x < 8) x = 8;
    if (x > 240) x = 240;
    sy += 2;
    if (sy > 230) { sy = 0; sx = 8 + rnd(232); miss++; beep(800); }
    if (Math.abs(sx - x) < 10 && Math.abs(sy - 200) < 10) {
      score++;
      beep(80);
      print(7, 1, score);
      sy = 0; sx = 8 + rnd(232);
    }
    sprite.put(0, 1, x, 200, 0);
    sprite.put(1, 2, sx, sy, 1);
    vsync();
  }`;

  // t: せりふ / en: 英語 / at: 光らせる 場所 / code: キャラが 書く プログラム / wait: 'run' は 実行されるまで 待つ / mine: 自分で かえる 番 / pose: 動き
  const RUN = (t, en) => ({ t: t || '黄色い「▶ 実行」を おしてみて！', en: en || 'Press the yellow “▶ Run” button!', at: '#go2', wait: 'run' });
  const ED = (t, en, code) => ({ t, en, at: '#edwrap', code });
  const SCR = (t, en, pose) => ({ t, en, at: '#cv', pose: pose || 'jump' });
  const BASIC = [
    { t: 'やあ！ RE-8 入門ツアーへ ようこそ。\nここでは JavaScript で 8 ビットの ゲーム機を うごかすよ。3 分で おわるよ。', en: 'Hi! Welcome to the RE-8 tour.\nHere you program an 8-bit game console in JavaScript. It takes 3 minutes.', pose: 'wave' },
    ED('ここが プログラムを 書く ところ。\nまず 1 行、ぼくが 書いてみるね。', 'This is where you write the program.\nLet me write the first line.', B1),
    ED('print(よこ, たて, 字) は 画面に 字を 出す 命令。\n画面は よこ 32 ます、たて 30 ます だよ。', 'print(x, y, text) shows text on the screen.\nThe screen is 32 squares across and 30 down.'),
    RUN(),
    SCR('HELLO RE-8 と 出たね！\nきみの プログラムが、ゲーム機の 機械語に なって うごいたんだ。', 'There it is: HELLO RE-8!\nYour program became machine code and ran inside the console.'),
    ED('つぎは 背景の 絵。tile.set で 8×8 の 絵を 作って、tile.put で ならべるよ。\n数字の 0〜3 が 色だよ。', 'Next, a background picture. tile.set makes an 8×8 picture and tile.put places it.\nThe digits 0–3 are colors.', B2),
    ED('for は くりかえし。i を 0 から 31 まで かえながら、よこ 1 列に じめんを ならべるよ。', 'for repeats. i goes from 0 to 31, placing ground all along the row.'),
    RUN('「▶ 実行」で 見てみよう！', 'Press “▶ Run” to see it!'),
    SCR('下に じめんが できたね。', 'Now there is ground at the bottom.'),
    ED('こんどは うごく キャラ (スプライト)。sprite.set で 絵を 作り、sprite.put で 出すよ。\nwhile (true) は ずっと くりかえし。vsync() で 1 コマ 待つ (1 秒 60 コマ)。', 'Now a moving character (a sprite). sprite.set makes the picture and sprite.put shows it.\nwhile (true) repeats forever. vsync() waits one frame (60 per second).', B3),
    ED('stick(0) は 十字キーの 向き。3 が 右、7 が 左。\n右なら x を ふやして、左なら へらすよ。', 'stick(0) is the D-pad direction: 3 is right, 7 is left.\nRight adds to x, left subtracts.'),
    RUN(),
    SCR('十字キー (パソコンは やじるしキー) で、キャラを 左右に うごかしてみて！', 'Move the character left and right with the D-pad (arrow keys on a computer)!', 'wave'),
    ED('音も 出せるよ。strig(0) は A ボタン。\nおして いる あいだ beep で ピッと 鳴らすよ。', 'Sound too! strig(0) is the A button.\nWhile it is pressed, beep makes a sound.', B4),
    RUN(),
    SCR('A ボタン (パソコンは X キー) を おしてみて！', 'Press the A button (X key on a computer)!', 'wave'),
    { t: 'こんどは きみの 番！\nx += 2 の 2 を 4 に かえて、「▶ 実行」を おしてみて。はやく なるよ。', en: 'Your turn!\nChange the 2 in x += 2 to 4 and press “▶ Run”. It gets faster.', at: '#edwrap', wait: 'run', mine: 1 },
    SCR('できたね！ 数を かえて ためす。\nこれが いちばんの 近道だよ。', 'You did it! Change numbers and try.\nThat is the fastest way to learn.'),
    { t: 'サンプルの ゲームの プログラムも 開けるよ。\n中を 見て まねしよう。', en: 'You can open the programs of the sample games here.\nLook inside and copy ideas.', at: '#samplebtn' },
    { t: '命令を わすれたら「命令一覧」を 見てね。', en: 'If you forget a command, check “Commands”.', at: '#refbtn' },
    { t: 'これで はじめての ツアーは おしまい。\nつぎは「ゲームを 作る ツアー」で、ゲームを 1 つ 作ろう！', en: 'That is the end of the first tour.\nNext, make a whole game in the “Make-a-game tour”!', pose: 'dance', end: 1 },
  ];
  const GAME = [
    { t: 'ゲームを 作る ツアーへ ようこそ。\nおちて くる ほしを ひろう ゲームを、5 だんかいで 作るよ。', en: 'Welcome to the make-a-game tour.\nWe will build a game where you catch falling stars, in 5 steps.', pose: 'wave' },
    ED('1. まず じぶんの キャラ。十字キーで 左右に うごく。\nx が 8 より 小さく、240 より 大きく ならない ように して、画面から 出ないように するよ。', '1. First, your character. It moves left and right with the D-pad.\nx stays between 8 and 240 so it never leaves the screen.', G0),
    RUN(), SCR('左右に うごかしてみて。はしで 止まるね。', 'Move left and right. It stops at the edges.', 'wave'),
    ED('2. ほしを おとす。sy (ほしの たて) を 毎コマ 2 ずつ ふやすよ。\n下まで 来たら 上に もどして、rnd(232) で よこの 場所を でたらめに するよ。', '2. Drop a star. sy (the star’s height) grows by 2 every frame.\nAt the bottom it goes back to the top, and rnd(232) picks a random spot across.', G1),
    RUN(), SCR('ほしが ふって くるね。', 'Stars are falling.'),
    ED('3. ひろう しかけ。Math.abs は 差の 大きさ。\nほしと キャラが 10 より ちかければ「ひろった」。score を ふやして、ピッと 鳴らすよ。', '3. Catching. Math.abs gives the size of a difference.\nIf the star is closer than 10 to you, you caught it: score goes up and it beeps.', G2),
    RUN(), SCR('ほしを ひろってみて！ SCORE が ふえるよ。', 'Catch the stars! SCORE goes up.', 'wave'),
    ED('4. 音楽。bgm は MML で 曲を 鳴らす。\nC D E F G A B が ドレミ、O は 高さ、L は 長さ、T は 速さ。1 つめが メロディ、2 つめが ベースだよ。', '4. Music. bgm plays a tune written in MML.\nC D E F G A B are the notes, O is the octave, L the length, T the tempo. The first part is the melody, the second the bass.', G3),
    RUN(), SCR('曲が 鳴ったね。(出ない ときは 音量を 見てね)', 'Hear the music? (If not, check your volume.)'),
    ED('5. ゲーム オーバー。ほしを 下まで おとすと miss が ふえて、3 回で おわり。\nA ボタンで もう いちど はじまるよ。これで ゲームの 形が できた！', '5. Game over. Each star that reaches the bottom adds to miss; at 3 the game ends.\nPress A to play again. Now it is a real game!', G4),
    RUN(), SCR('あそんでみて！ 3 回 おとすと GAME OVER。', 'Play it! Miss 3 stars and it is GAME OVER.', 'wave'),
    { t: 'こんどは きみの 番！\nsy += 2 の 2 を 3 に して、ほしを 速く してみて。「▶ 実行」で ためそう。', en: 'Your turn!\nChange the 2 in sy += 2 to 3 to make the stars faster, then press “▶ Run”.', at: '#edwrap', wait: 'run', mine: 1 },
    SCR('むずかしく なったね！ 数を かえると、ゲームの 手ごたえが かわるよ。', 'Harder now! Changing numbers changes how the game feels.'),
    { t: 'できた ゲームは ≡ の メニューから カセットの 絵で 保存できるよ。\nこれで ツアーは おしまい。じぶんの ゲームを 作ってみよう！', en: 'You can save your game as a cartridge picture from the ≡ menu.\nThat is the end of the tour. Go make your own game!', at: '#menub', pose: 'dance', end: 1 },
  ];
  const COURSE = { basic: BASIC, game: GAME }, NEXTC = { basic: ['game', 'ゲームを 作る ツアーへ', 'Make-a-game tour'] };
  const POSE = { talk: [0, 0, 5, 0], wave: [0, 5, 0, 5], type: [0, 1, 0, 3], jump: [0, 2, 0, 2, 4], dance: [0, 1, 2, 3, 4, 5, 2, 5] };
  const $ = id => document.getElementById(id), ta = $('src');
  let STEPS = BASIC, on = false, name = 'basic', i = 0, orig = '', seen = 0, pose = 'talk', tick = 0, timers = [], typing = 0;
  const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; return e; };
  const W = (ja, en) => EN ? en : ja;
  const hole = el('div', 'tour-hole'), box = el('div', 'tour-box',
    '<canvas width="16" height="18"></canvas><div class="tour-say"><p></p><div class="tour-nav"><span class="tour-n"></span><button type="button" data-a="back"></button><button type="button" data-a="keep" class="keep"></button><button type="button" data-a="more" class="tomid"></button><button type="button" data-a="next" class="go"></button></div></div><button type="button" class="tour-x" data-a="quit">×</button>');
  box.querySelector('[data-a=back]').textContent = W('もどる', 'Back'); box.querySelector('[data-a=keep]').textContent = W('プログラムを のこす', 'Keep the program');
  box.querySelector('.tour-x').setAttribute('aria-label', W('ツアーを やめる', 'Quit the tour'));
  const cv = box.querySelector('canvas'), g = cv.getContext('2d'), say = box.querySelector('p'), nextB = box.querySelector('[data-a=next]'), backB = box.querySelector('[data-a=back]');
  const draw = () => { const f = F[POSE[pose][tick % POSE[pose].length]]; g.clearRect(0, 0, 16, 18);
    for (let y = 0; y < 18; y++) for (let x = 0; x < 16; x++) { const c = COL[f[y][x]]; if (c) { g.fillStyle = c; g.fillRect(x, y, 1, 1); } } };
  const later = (fn, ms) => { const t = setTimeout(fn, ms); timers.push(t); return t; };
  const clear = () => { timers.forEach(clearTimeout); timers = []; typing++; };
  const narrow = () => matchMedia('(max-width: 979px)').matches;
  const setCode = text => { ta.value = text; ta.dispatchEvent(new Event('input')); };
  const runs = () => window.re8runs || 0;
  function place() {
    if (!on) return;
    const s = STEPS[i], t = s.at && document.querySelector(s.at), r = t && t.offsetParent ? t.getBoundingClientRect() : null;
    if (r) { const p = 6; hole.style.cssText = `left:${r.left - p}px;top:${r.top - p}px;width:${r.width + p * 2}px;height:${Math.min(r.height, innerHeight) + p * 2}px`; }
    else hole.style.cssText = 'left:50%;top:50%;width:0;height:0;border-width:0';
    box.classList.toggle('top', !!r && r.top + Math.min(r.height, 160) / 2 > innerHeight * .55);
  }
  // せりふは 1 文字ずつ (ふきだしを おすと 全部)。文字に あわせて ピピピ
  let full = '', shown = 0, sayT = 0, ac = null;
  const blip = (hz = 1245, at = 0, len = .055, loud = .04) => { try {
    ac = ac || new (window.AudioContext || window.webkitAudioContext)(); if (ac.state !== 'running') { ac.resume().catch(() => {}); return; }
    const t = ac.currentTime + at, car = ac.createOscillator(), mod = ac.createOscillator(), depth = ac.createGain(), vol = ac.createGain();
    car.frequency.value = hz; mod.frequency.value = hz * 2; depth.gain.setValueAtTime(hz * .9, t); depth.gain.exponentialRampToValueAtTime(40, t + len * .8);
    vol.gain.setValueAtTime(loud, t); vol.gain.exponentialRampToValueAtTime(.0006, t + len);
    mod.connect(depth); depth.connect(car.frequency); car.connect(vol); vol.connect(ac.destination); car.start(t); mod.start(t); car.stop(t + len + .01); mod.stop(t + len + .01);
  } catch (_) {} };
  const finish = () => { clearInterval(sayT); box.classList.remove('saying'); say.textContent = full; };
  function talk(text) { clearInterval(sayT); full = text; shown = 0; say.textContent = ''; box.classList.add('saying');
    sayT = setInterval(() => { shown++; say.textContent = full.slice(0, shown); if (shown % 2 === 1 && /\S/.test(full[shown - 1] || '')) blip(); if (shown >= full.length) finish(); }, 28); }
  say.onclick = () => { if (box.classList.contains('saying')) finish(); };
  // キャラが プログラムを 書く (前と 同じ ところは そのまま、ちがう ところから 1 文字ずつ)
  function type(text, done) {
    const my = ++typing, from = ta.value; let n = 0;
    while (n < from.length && n < text.length && from[n] === text[n]) n++;
    setCode(text.slice(0, n)); pose = 'type';
    const step = () => { if (my !== typing) return; if (n >= text.length) { pose = 'talk'; done && done(); return; } n = Math.min(text.length, n + (text[n] === ' ' ? 2 : 1)); setCode(text.slice(0, n)); ta.scrollTop = ta.scrollHeight; later(step, text[n - 1] === '\n' ? 90 : 14); };
    later(step, 400);
  }
  function go(n) {
    clear(); i = Math.max(0, Math.min(STEPS.length - 1, n)); const s = STEPS[i];
    if (narrow()) window.edSub && edSub(s.at === '#cv' || s.at === '#menub' ? 'run' : 'ed');
    pose = s.pose || 'talk'; talk(W(s.t, s.en));
    box.querySelector('.tour-n').textContent = (i + 1) + ' / ' + STEPS.length;
    backB.hidden = i === 0 || !!s.end; nextB.disabled = false; seen = runs();
    nextB.textContent = s.end ? W('おわる', 'Finish') : s.wait ? (s.mine ? W('とばす', 'Skip') : W('かわりに おして', 'Press it for me')) : i === 0 ? W('うん、はじめる！', 'OK, let’s go!') : s.at === '#cv' ? W('できた！ つぎへ', 'Done! Next') : W('うん、つぎへ', 'OK, next');
    box.classList.toggle('end', !!s.end);
    let want = null; for (let k = 0; k <= i; k++) if (STEPS[k].code) want = STEPS[k].code;
    const mineAt = STEPS.findIndex(x => x.mine);
    if (s.code) type(s.code);
    else if (want !== null && (mineAt < 0 || i < mineAt) && ta.value !== want) setCode(want);
    const t = s.at && document.querySelector(s.at); if (t && t.offsetParent) t.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    place(); later(place, 350); later(place, 800);
    if (s.wait) { const my = typing, w = () => { if (my !== typing || !on) return; if (runs() > seen) later(() => go(i + 1), 500); else later(w, 80); }; w(); }
  }
  function stop(keep) {
    clear(); clearInterval(sayT); on = false; hole.remove(); box.remove(); document.body.classList.remove('tour-on');
    if (!keep && ta.value !== orig) setCode(orig);
  }
  box.onclick = e => { const b = e.target.closest('[data-a]'); if (!b) return; const a = b.dataset.a, s = STEPS[i];
    if (a === 'quit') stop(false);
    else if (a === 'back') go(i - 1);
    else if (a === 'keep') stop(true);
    else if (a === 'more') { const n = NEXTC[name]; stop(true); if (n) start(n[0]); }
    else if (s.end) stop(false);
    else if (s.wait && !s.mine) { nextB.disabled = true; clear(); const c = STEPS.slice(0, i + 1).reverse().find(x => x.code); if (c) setCode(c.code); $('go2').click(); later(() => go(i + 1), 500); }
    else go(i + 1); };
  function start(which) {
    if (on) return; name = COURSE[which] ? which : 'basic'; STEPS = COURSE[name];
    if (window.tab) tab('make', true);
    box.classList.toggle('c-more', !!NEXTC[name]); if (NEXTC[name]) box.querySelector('[data-a=more]').textContent = W(NEXTC[name][1], NEXTC[name][2]);
    on = true; orig = ta.value; document.body.append(hole, box); document.body.classList.add('tour-on');
    setCode(''); go(0);
  }
  window.RE8TOUR = start;
  setInterval(() => { if (on) { tick++; draw(); } }, 320);
  addEventListener('scroll', place, true); addEventListener('resize', place);
  document.addEventListener('keydown', e => { if (on && e.key === 'Escape') stop(false); });
  const menu = $('tourmenu'); if (menu) menu.onclick = e => { const b = e.target.closest('[data-c]'); if (b) { menu.hidden = true; $('tourbtn').setAttribute('aria-expanded', 'false'); if (on) stop(false); start(b.dataset.c); } };
  document.addEventListener('click', e => { const a = e.target.closest('[data-tour]'); if (a) { e.preventDefault(); if (on) stop(false); start(a.dataset.tour); } });
  const q = new URLSearchParams(location.search).get('tour'); if (q !== null) setTimeout(() => start(q === 'game' || q === '2' ? 'game' : 'basic'), 900);
})();
