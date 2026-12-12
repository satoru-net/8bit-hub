// 対照表の スクリーンショットを 撮る: 元の ROM と 日本語版で 同じ 操作をして 同じ 場面を PPM に 書く。
// usage: node shots.mjs <rom> <prefix> [lang]   (jsnes が 要る)
// lang (a8 / a9 / aa / ab = Sram_Language_u8) を つけると、その 言葉の 設定で、設定の 表に 使う 場面だけ 撮る。
import fs from 'fs'; import { NES, Controller } from 'jsnes';
const [rom, pre, lang] = process.argv.slice(2);
let fb = null, nes;
const mk = () => { nes = new NES({ onFrame: b => { fb = b; }, onAudioSample: () => {} }); nes.loadROM(fs.readFileSync(rom).toString('binary')); if (lang) nes.cpu.mem[0x6d00] = parseInt(lang, 16); };
const step = (n = 1) => { for (let i = 0; i < n; i++) nes.frame(); };
const tap = (b, hold = 6, after = 40) => { nes.buttonDown(1, Controller['BUTTON_' + b]); step(hold); nes.buttonUp(1, Controller['BUTTON_' + b]); step(after); };
const hold = (b, n) => { nes.buttonDown(1, Controller['BUTTON_' + b]); step(n); nes.buttonUp(1, Controller['BUTTON_' + b]); };
const shot = (name) => { const o = Buffer.alloc(61440 * 3); for (let i = 0; i < 61440; i++) { const v = fb[i]; o[i*3] = v & 255; o[i*3+1] = v >> 8 & 255; o[i*3+2] = v >> 16 & 255; } fs.writeFileSync(`${pre}${name}.ppm`, Buffer.concat([Buffer.from('P6\n256 240\n255\n'), o])); };
// 途中の 場面: 題名の 画面の 隠しコマンド (下 左 B 上 右 右 左 右、セーブが ない とき) で 始める 場所を えらび、
// Anna を 機械や 人の 前に 動かして (メモリの 位置を 書きかえ) B で 使う。
const startAt = (n) => { mk(); step(149); tap('START', 6, 94); for (const b of ['DOWN','LEFT','B','UP','RIGHT','RIGHT','LEFT','RIGHT']) tap(b, 4, 12); step(30); for (let i = 0; i < n; i++) tap('DOWN', 4, 10); tap('START', 6, 200); };
const goDevice = (d) => { const m = nes.cpu.mem; const x = m[0x420 + d] * 16 + 8, y = m[0x410 + d] * 16 + 8; m[0x43] = x & 255; m[0x44] = x >> 8; m[0x45] = y & 255; m[0x46] = y >> 8; step(40); };
const KEY = { A: 'A', B: 'B', U: 'UP', D: 'DOWN', L: 'LEFT', R: 'RIGHT' };
const scene = (name, n, dev, keys) => { startAt(n); goDevice(dev); for (const c of keys) tap(KEY[c], 4, 60); step(150); shot(name); };   // 字が 出きるまで 待つ
if (lang) {   // 設定の 画面、会話、マニュアル (紙 3)、機械の 画面
  mk(); step(149); tap('START', 6, 94); shot('title'); tap('DOWN'); tap('START', 6, 120); shot('settings'); tap('B', 6, 120);
  tap('UP'); tap('START', 6, 94); tap('START', 6, 60); for (let i = 0; i < 12; i++) tap('A', 6, 94);
  hold('LEFT', 30); tap('B', 4, 60); shot('dialog'); for (let i = 0; i < 3; i++) tap('A', 4, 60);
  for (let fl = 42; fl < 87; fl++) nes.cpu.mem[0x0700 + (fl >> 3)] |= 1 << (fl & 7);
  tap('START', 6, 94); tap('DOWN', 6, 80); for (let i = 0; i < 4; i++) tap('DOWN', 4, 30); tap('RIGHT', 4, 30); tap('RIGHT', 4, 30);
  tap('A', 4, 90); tap('A', 4, 90); shot('manual');
  scene('program', 25, 0, 'BADAAADADDAAADADDDA'); scene('opcodes', 18, 3, 'BA'); scene('fake2', 22, 2, 'B');
  process.exit();
}
mk(); step(149); tap('START', 6, 94); shot('01_title');
tap('START', 6, 94); tap('START', 6, 60); step(60); shot('02_prologue');
for (let i = 0; i < 12; i++) tap('A', 6, 94);
const sram = nes.cpu.mem.slice(0x6000, 0x8000);
hold('LEFT', 30); tap('B', 4, 60); shot('03_dialog1'); tap('A', 4, 60); shot('04_dialog2'); tap('A', 4, 60); tap('A', 4, 60);
tap('START', 6, 94); shot('05_pause');
tap('START', 6, 94);
for (let fl = 42; fl < 87; fl++) nes.cpu.mem[0x0700 + (fl >> 3)] |= 1 << (fl & 7);
tap('START', 6, 94); tap('DOWN', 6, 80); tap('A', 4, 70); shot('06_paper');
mk(); for (let i = 0; i < 0x2000; i++) nes.cpu.mem[0x6000 + i] = sram[i];
step(149); tap('START', 6, 94); shot('07_title_continue');
tap('DOWN'); tap('START', 6, 60); shot('08_erase');
tap('B', 6, 60); tap('DOWN'); tap('START', 6, 120); step(600); shot('09_credits');
scene('10_alex', 8, 0, 'B');                      // 礼拝堂で 待つ アレックス
scene('11_mermaid', 7, 4, 'B');                   // 人魚の 村の 人
scene('12_sign', 11, 0, 'B');                    // 看板
scene('13_screen', 21, 2, 'B');                   // 画面の 文
scene('14_program', 25, 0, 'BADAAADADDAAADADDDA'); // 機械の 画面: 命令を 3 つ 書いた ところ
scene('15_opcodes', 18, 3, 'BA');                 // 機械の 画面: 命令の メニュー
scene('16_fake1', 22, 0, 'B');                    // 壊れた 機械の 画面
scene('17_fake2', 22, 2, 'B');
