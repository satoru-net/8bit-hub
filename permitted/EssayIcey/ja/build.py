#!/usr/bin/env python3
# Essay Icey 非公式 日本語版の 組み立て。元の ROM (../essay_icey.nes) の 文を 入れかえ、かなを 背景の 空きタイルに 置く。
# usage: python3 build.py <出力.nes>
# しくみ: 会話は 128 バイト ($64 + 30 字 + $65 …) を そのまま VRAM に 書くので、字の 番号 = タイルの 番号。
#  英字・数字・記号は 元の まま。かなは 背景の 表 0 の 空きタイル ($A0-$FF, $68-$6F, $5B-$5F, $19-$1F, $22-$2B) に 置く
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from text import T, END
FONT = json.load(open(H + '/../../ColdStarving/ja/kana8.json', encoding='utf-8'))
rom = bytearray(open(H + '/../original/essay_icey.nes', 'rb').read()); CHR = 16 + 0x8000
PUN = {'、': ',', '。': '.'}
allc = set(c for v in T.values() for s in v for c in s) | set(c for _, j in END for c in j)
kana = sorted(c for c in allc if ord(c) > 127 and c not in PUN)
SLOTS = list(range(0xa0, 0x100)) + list(range(0x68, 0x70)) + list(range(0x5b, 0x60)) + list(range(0x19, 0x20)) + list(range(0x22, 0x2c))
assert len(kana) <= len(SLOTS), (len(kana), len(SLOTS))
for t in SLOTS: assert not any(rom[CHR + t * 16:CHR + t * 16 + 16]), hex(t)
M = dict(zip(kana, SLOTS))
for c, t in M.items():
    g = bytes(FONT[c]); rom[CHR + t * 16:CHR + t * 16 + 16] = g + g
def enc(s, w):
    s = ''.join(PUN.get(c, c) for c in s); assert len(s) <= w, (s, len(s))
    return bytes(M[c] if c in M else ord(c) for c in s.ljust(w))
# 元の 文
src = open(H + '/../original/chucks_prg.p65').read().split('\n'); import re
blocks = {}; cur = None
for l in src:
    m = re.match(r'^(\w+):', l)
    if m: cur = m.group(1)
    m = re.match(r'^\.byte "(.*)"', l)
    if m and cur in T: blocks.setdefault(cur, []).append(m.group(1))
def box(lines): return b'\x64' + b'\x65\x64'.join(l for l in lines) + b'\x65'
assert set(blocks) == set(T), set(blocks) ^ set(T)
for k, ja in T.items():
    o = box([s.encode() for s in blocks[k]]); assert rom.count(o) == 1, (k, rom.count(o))
    n = box([enc(s, 30) for s in (ja + [''] * 4)[:4]]); assert len(n) == 128
    i = rom.find(o); rom[i:i + 128] = n
for en, ja in END:
    o = en.encode(); assert rom.count(o) == 1, en
    s = ''.join(PUN.get(c, c) for c in ja); p = (32 - len(s)) // 2
    rom[rom.find(o):rom.find(o) + 32] = enc(' ' * p + s, 32)
# 題の 画面の「CHUCKS CHALLENGE」(= チャックの 挑戦) を かなに (2026-12-16、持ち主の 指示)。字の 番号 = タイルの 番号
o = bytes(8) + b'CHUCKS\x00CHALLENGE' + bytes(8); assert rom.count(o) == 1
s = 'チャックの ちょうせん'; p = (32 - len(s)) // 2
rom[rom.find(o):rom.find(o) + 32] = bytes(M[c] if c in M else 0 for c in ' ' * p + s + ' ' * (32 - p - len(s)))
open(sys.argv[1], 'wb').write(rom)
print('kana %d / %d tiles' % (len(kana), len(SLOTS)))
