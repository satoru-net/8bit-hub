#!/usr/bin/env python3
# Essay Icey 非公式 日本語版の 組み立て。元の ROM (../essay_icey.nes) の 文を 入れかえ、かなを 背景の 空きタイルに 置く。
# usage: python3 build.py <出力.nes>
# しくみ: 会話は 128 バイト ($64 + 30 字 + $65 …) を そのまま VRAM に 書くので、字の 番号 = タイルの 番号。
#  英字・数字・記号は 元の まま。かなは 背景の 表 0 の 空きタイル ($A0-$FF, $68-$6F, $5B-$5F, $19-$1F, $22-$2B) に 置く
import sys, os, json
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from text import T, END
FONT = json.load(open(H + '/../../ColdStarving/ja/kana8.json', encoding='utf-8'))
rom = bytearray(open(H + '/../original/essay_icey.nes', 'rb').read()); CHR = 16 + 0x8000
PUN = {}  # 。、 は 下の 空きタイルに 本物の 形で 置く (2026-12-16。前は . , で 代用)
allc = set(c for v in T.values() for s in v for c in s) | set(c for _, j in END for c in j)
kana = sorted(c for c in allc if ord(c) > 127 and c not in '。、')
SLOTS = list(range(0xa0, 0x100)) + list(range(0x68, 0x70)) + list(range(0x5b, 0x60)) + list(range(0x19, 0x20)) + list(range(0x22, 0x2c))
assert len(kana) <= len(SLOTS), (len(kana), len(SLOTS))
for t in SLOTS: assert not any(rom[CHR + t * 16:CHR + t * 16 + 16]), hex(t)
M = dict(zip(kana, SLOTS))
# かなの 置き場は 満員なので、。と 、 は 空いて いて 文に 出ない「/」「-」の タイルに 置く
assert not any(rom[CHR + 0x2f * 16:CHR + 0x30 * 16]) and not any(rom[CHR + 0x2d * 16:CHR + 0x2e * 16])
M['。'] = 0x2f; M['、'] = 0x2d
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
# 会話を 1 行 おきに 出す (行が つまって 読みにくい ため、2026-12-16)。窓は 7 行 あるので 0・2・4・6 行目に 書く。
# write_text ($8959) を あき場所 ($F040) の 新しい 手順へ とばす。1 行ごとに vblank を 待つ (書く 量は 元と 同じ 128 バイト)
P = 16
W = bytes([0xA0, 0x00, 0xA2, 0x80, 0x20, 0x9E, 0x81, 0xA9, 0x26, 0x8D, 0x06, 0x20, 0xA9, 0xA0, 0x8D, 0x06, 0x20, 0xB1, 0x09])
assert rom[P + 0x0959:P + 0x0959 + len(W)] == W
NEW = 0xF040; assert not any(rom[P + NEW - 0x8000 - 3:P + NEW - 0x8000 + 64])
code = bytes([0xA0, 0x00,                  # ldy #0
  0x20, 0x9E, 0x81,                        # L: jsr wait_vblank
  0x98, 0x0A, 0x18, 0x69, 0xA0, 0x48,      # tya / asl / clc / adc #$a0 / pha   (下の 位: A0 E0 20 60)
  0xA9, 0x26, 0x69, 0x00, 0x8D, 0x06, 0x20,# lda #$26 / adc #0 / sta $2006       (上の 位: 26 26 27 27)
  0x68, 0x8D, 0x06, 0x20,                  # pla / sta $2006
  0xB1, 0x09, 0x8D, 0x07, 0x20, 0xC8,      # I: lda (arg1),y / sta $2007 / iny
  0x98, 0x29, 0x1F, 0xD0, 0xF5,            # tya / and #$1f / bne I
  0xA9, 0x00, 0x8D, 0x05, 0x20, 0x8D, 0x05, 0x20,  # スクロールを 0 に もどす
  0xC0, 0x80, 0xD0, 0xD5,                  # cpy #$80 / bne L
  0x60])                                   # rts
assert code[31] == 0xD0 and 33 + (code[32] - 256) == 22 and code[-3] == 0xD0 and len(code) - 1 + (code[-2] - 256) == 2   # 分岐の 行き先
rom[P + NEW - 0x8000:P + NEW - 0x8000 + len(code)] = code
rom[P + 0x0959:P + 0x095C] = bytes([0x4C, NEW & 0xFF, NEW >> 8])
# ふだんの 歩きを 元の 2 倍、B を 押して いる 間は 4 倍の 速さに (2026-12-16、持ち主の 指示)。
# main の「jsr update_position」($805A) を 下の 手順に かえ、update_position を 2 回 (B なら 4 回) よぶ
# (毎回 消える player_moving を もどして)。元の con1 は ときどき 乱れるので、B は ここで コントローラーを 読みなおす
UP = bytes([0x20, 0x67, 0x8A]); assert rom[P + 0x005A:P + 0x005D] == UP and rom[P + 0x0A67:P + 0x0A6B] == bytes([0xA5, 0x03, 0xF0, 0x78])
DASH = 0xF080; assert not any(rom[P + DASH - 0x8000 - 8:P + DASH - 0x8000 + 64])
code = bytes([0xA5, 0x03, 0x48,            # lda player_moving / pha
  0x20, 0x67, 0x8A,                        # jsr update_position   (1 回目)
  0x68, 0x48, 0x85, 0x03,                  # pla / pha / sta player_moving
  0x20, 0x67, 0x8A,                        # jsr update_position   (2 回目)
  0xA9, 0x01, 0x8D, 0x16, 0x40,            # lda #1 / sta $4016   (読みなおし)
  0x4A, 0x8D, 0x16, 0x40,                  # lsr / sta $4016
  0xAD, 0x16, 0x40,                        # lda $4016  (A ボタン、すてる)
  0xAD, 0x16, 0x40, 0x29, 0x01,            # lda $4016 / and #1  (B ボタン)
  0xF0, 0x0D,                              # beq おわり
  0x68, 0x48, 0x85, 0x03, 0x20, 0x67, 0x8A,# pla / pha / sta / jsr  (3 回目)
  0x68, 0x85, 0x03, 0x4C, 0x67, 0x8A,      # pla / sta / jmp update_position  (4 回目)
  0x68, 0x60])                             # おわり: pla / rts
assert code[30] == 0xF0 and 32 + code[31] == len(code) - 2   # 分岐の 行き先
rom[P + DASH - 0x8000:P + DASH - 0x8000 + len(code)] = code
rom[P + 0x005A:P + 0x005D] = bytes([0x20, DASH & 0xFF, DASH >> 8])
# 元からの バグ直し: clear_text ($892A) は 7 行 (224 バイト) を 1 回の vblank で 書くので 時間が 足りず、
# 描いて いる 最中に はみ出して 窓の 線が こわれる。1 行ずつ vblank を 待って 消す 手順に かえる
CL = bytes([0x20, 0x9E, 0x81, 0xA9, 0x26, 0x8D, 0x06, 0x20, 0xA9, 0xA0, 0x8D, 0x06, 0x20, 0xA0, 0x07])
assert rom[P + 0x092A:P + 0x092A + len(CL)] == CL
CLR = 0xF0C0
code = bytes([0xA0, 0x00,                  # ldy #0
  0x20, 0x9E, 0x81,                        # L: jsr wait_vblank
  0x98, 0x0A, 0x0A, 0x0A, 0x0A, 0x0A,      # tya / asl ×5  (行 × 32)
  0x18, 0x69, 0xA0, 0x48,                  # clc / adc #$a0 / pha
  0xA9, 0x26, 0x69, 0x00, 0x8D, 0x06, 0x20,# lda #$26 / adc #0 / sta $2006
  0x68, 0x8D, 0x06, 0x20,                  # pla / sta $2006
  0xA9, 0x64, 0x8D, 0x07, 0x20,            # 左の 線
  0xA9, 0x20, 0xA2, 0x1E,                  # lda #' ' / ldx #30
  0x8D, 0x07, 0x20, 0xCA, 0xD0, 0xFA,      # I: sta $2007 / dex / bne I
  0xA9, 0x65, 0x8D, 0x07, 0x20,            # 右の 線
  0xA9, 0x00, 0x8D, 0x05, 0x20, 0x8D, 0x05, 0x20,  # スクロールを 0 に
  0xC8, 0xC0, 0x07, 0xD0, 0xC7,            # iny / cpy #7 / bne L
  0x60])
assert code[39] == 0xD0 and 41 + code[40] - 256 == 35 and code[-3] == 0xD0 and len(code) - 1 + code[-2] - 256 == 2
rom[P + CLR - 0x8000:P + CLR - 0x8000 + len(code)] = code
rom[P + 0x092A:P + 0x092D] = bytes([0x4C, CLR & 0xFF, CLR >> 8])
open(sys.argv[1], 'wb').write(rom)
print('kana %d / %d tiles' % (len(kana), len(SLOTS)))
