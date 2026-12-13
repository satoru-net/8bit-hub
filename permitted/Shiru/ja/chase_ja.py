#!/usr/bin/env python3
"""Chase (Shiru、パブリックドメイン) の 文字を 日本語に する。ROM の 文字タイルを 足して、文字列を 同じ 長さで 書きかえる。
usage: chase_ja.py Chase.nes font.json out.nes"""
import sys, json
src, fontp, out = sys.argv[1:4]
d = bytearray(open(src, 'rb').read()); font = json.load(open(fontp, encoding='utf-8'))
PRG, CHR = 16, 16 + 16384
A = lambda s: bytes(0 if c == ' ' else ord(c) - 0x20 for c in s)          # 元の 文字は タイル番号 = 文字コード - 0x20
texts = [('PRESS  START', ' スタートを おしてね '), ('ALL GEMS COLLECTED!', '  ほうせきを ぜんぶ とった!   '),
         ('LEVEL:', ' ステージ:'), ('GEMS:', 'ほうせき:'), ('LIVES:', '  のこり:')]
tile, nxt = {}, 0xA0                                                         # 0xA0〜 は 2 つの 絵の 表の どちらでも 空いて いて、どの 画面でも 使われて いない
def T(c):
    global nxt
    if c == ' ': return 0
    if ord(c) < 0x60: return ord(c) - 0x20
    if c not in tile:
        for bank in (0, 4096):
            at = CHR + bank + nxt * 16; assert not any(d[at:at + 16]), '空きで ない タイル'
            d[at + 8:at + 16] = bytes(font[c])                               # 元の 字と 同じく 2 枚目の 面だけに かく
        tile[c] = nxt; nxt += 1
    return tile[c]
for en, ja in texts:
    old, new = A(en), bytes(T(c) for c in ja)
    assert len(old) == len(new), (en, len(old), len(new))
    at = d.find(old, PRG, CHR); assert at > 0 and d.find(old, at + 1, CHR) < 0, en
    d[at:at + len(old)] = new
open(out, 'wb').write(d); print('かな', len(tile), 'タイル')
