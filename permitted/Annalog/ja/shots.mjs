// 対照表の スクリーンショットを 撮る: 元の ROM と 日本語版で 同じ 操作をして 同じ 場面を PPM に 書く。
// usage: node shots.mjs <rom> <prefix>   (jsnes が 要る)
import fs from 'fs'; import { NES, Controller } from 'jsnes';
const [rom, pre] = process.argv.slice(2);
let fb = null, nes;
const mk = () => { nes = new NES({ onFrame: b => { fb = b; }, onAudioSample: () => {} }); nes.loadROM(fs.readFileSync(rom).toString('binary')); };
const step = (n = 1) => { for (let i = 0; i < n; i++) nes.frame(); };
const tap = (b, hold = 6, after = 40) => { nes.buttonDown(1, Controller['BUTTON_' + b]); step(hold); nes.buttonUp(1, Controller['BUTTON_' + b]); step(after); };
const hold = (b, n) => { nes.buttonDown(1, Controller['BUTTON_' + b]); step(n); nes.buttonUp(1, Controller['BUTTON_' + b]); };
const shot = (name) => { const o = Buffer.alloc(61440 * 3); for (let i = 0; i < 61440; i++) { const v = fb[i]; o[i*3] = v & 255; o[i*3+1] = v >> 8 & 255; o[i*3+2] = v >> 16 & 255; } fs.writeFileSync(`${pre}${name}.ppm`, Buffer.concat([Buffer.from('P6\n256 240\n255\n'), o])); };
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
