#!/usr/bin/env python3
"""Shiru さんの Zooming Secretary (CC BY、PinWizz さんと 共作)・Lawn Mower・Lan Master (パブリックドメイン) の 文字を 日本語に する。
ソースは 使わず、ROM の 中の 画面 (neslib の RLE) と 文字タイルを 直接 書きかえる。非公式の 日本語訳。
使い方: shiru_ja.py 元の ROM の フォルダ font.json 出す フォルダ"""
import sys, json, hashlib
SRC, FONT, OUT = sys.argv[1:4]
font = json.load(open(FONT, encoding='utf-8'))

class Rom:
    def __init__(s, name, md5):
        s.name = name; s.d = bytearray(open(f'{SRC}/{name}.nes', 'rb').read())
        assert hashlib.md5(s.d).hexdigest() == md5, (name, 'ちがう 版の ROM', hashlib.md5(s.d).hexdigest())
        s.P = 16384 * s.d[4]; s.B = 0x10000 - s.P; s.tiles = {}
    def at(s, a): return 16 + a - s.B
    def put(s, a, old, new):
        o = s.at(a); assert s.d[o:o + len(old)] == bytes(old), (hex(a), s.d[o:o + len(old)].hex(), bytes(old).hex())
        assert len(old) == len(new), (hex(a), len(old), len(new)); s.d[o:o + len(new)] = bytes(new)
    def glyph(s, ch, t, col, bank=0):                       # 8x8 の 字を 1 色で かく
        o = 16 + s.P + bank * 4096 + t * 16; g = bytes(font[ch])
        s.d[o:o + 8] = g if col & 1 else bytes(8); s.d[o + 8:o + 16] = g if col & 2 else bytes(8)
    def save(s): p = f'{OUT}/{s.name}_ja.nes'; open(p, 'wb').write(s.d); print(p, hashlib.md5(s.d).hexdigest())

def pad(t, n, left=None):                                   # n 文字に そろえる (まん中よせ。left で 左の あきを 決める)
    assert len(t) <= n, (t, len(t), n); l = (n - len(t)) // 2 if left is None else left
    return ' ' * l + t + ' ' * (n - len(t) - l)

# ---- Zooming Secretary: 文字 = 文字コード - 0x20。使わなく なる 英字と 記号の タイルに かなを 入れる
def zooming():
    r = Rom('zooming_secretary', ZS)
    free = [0x03, 0x04, 0x05, 0x07, 0x08, 0x09, 0x0B, 0x0C, 0x0D, 0x0E, 0x1B, 0x1C, 0x1D, 0x1E, 0x1F, 0x20,
            0x31, 0x36, 0x38, 0x21, 0x24, 0x25, 0x26, 0x27, 0x2A, 0x2B, 0x2C, 0x2D, 0x2F, 0x34, 0x52, 0xE7]
    E = lambda t: [ord(c) - 0x20 for c in t]
    r.tiles['ち'] = 0x02; r.glyph('ち', 0x02, 2)           # 0x02 は 圧縮の しるしに 使う 画面が あるので、HUD にしか 出ない 字に する
    def J(t):
        o = []
        for c in t:
            if ord(c) < 0x60: o.append(ord(c) - 0x20); continue
            if c not in r.tiles: r.tiles[c] = free.pop(0); r.glyph(c, r.tiles[c], 2)
            o.append(r.tiles[c])
        return o
    for a, en, ja in ((0xE02A, 'PRESS  START', pad('スタートで はじめる', 12)),
                      (0xE07E, 'YOU MISSED TOO MANY CALLS!', pad('でんわに でなさすぎです!', 26)),
                      (0xE09B, 'YOU ARE FIRED!', pad('くびです!', 14)),
                      (0xE0AC, 'AND HIRED AGAIN!', pad('でも また やとわれました!', 16)),
                      (0xE1B5, 'YOU DID A GREAT JOB!', pad('よく がんばりました!', 20)),
                      (0xE1CC, 'NOW YOU CAN TAKE A REST!', pad('では やすめます!', 24)),
                      (0xF5D7, 'DAY:', 'ひにち:'), (0xF690, 'DAY:  CALL:', 'ひにち:   でんわ:'),
                      (0xF6A1, 'MISS:', '  ミス:')):
        r.put(a, E(en), J(ja))
    r.put(0xDCBD, E('DREAM CALL:'), J('ゆめ     でんわ:')); r.put(0xDCCE, E('MISS:'), J('  ミス:'))
    print('zooming かな', len(r.tiles), 'のこり', len(free)); r.save()

# ---- Lan Master: 文字は 使う 分だけの タイル。あいて いる 所と、使わなく なる 英字の 所に かなを 入れる
def lan():
    r = Rom('lan_master', LM); L = {' ': 0x00, 'L': 0x81, 'N': 0x85, 'A': 0xEA, '-': 0xEE, '%': 0xEF, '!': 0xF0}
    en = dict(L, E=0x82, V=0x83, O=0x84, I=0x86, T=0x87, M=0x88, R=0xE8, S=0xE9, U=0xEB, C=0xEC, D=0xED, Y=0xF1, G=0xF2, H=0xF3, F=0xD7, P=0xFB, W=0xFC, K=0xFD)
    free = [*range(0x66, 0x80), *range(0xD8, 0xE0), 0x82, 0x83, 0x84, 0x86, 0x87, 0x88, 0xE8, 0xE9, 0xEB, 0xEC, 0xED, 0xF1, 0xF2, 0xF3, 0xD7, 0xFB, 0xFC, 0xFD]
    def J(t, sp=0):
        o = []
        for c in t:
            if c == ' ': o.append(sp); continue
            if c in L: o.append(L[c]); continue
            if c not in r.tiles:
                r.tiles[c] = free.pop(0)
                for b in (0, 1): r.glyph(c, r.tiles[c], 3, b)
            o.append(r.tiles[c])
        return o
    # タイトルの メニュー (0x48〜0x52 の 英字を かなに。BGM は そのまま)
    tt = {}
    def T(t):
        for c in t:
            if c != ' ' and c not in tt:
                tt[c] = 0x48 + len(tt); assert tt[c] < 0x53
                for b in (0, 1): r.glyph(c, tt[c], 1, b)
        return [0 if c == ' ' else tt[c] for c in t]
    for old, ja in ((bytes.fromhex('48494a4b49'), 'スタート '), (bytes.fromhex('4c4d4e4f'), 'コード '), (bytes.fromhex('505152'), 'おと ')):
        o = r.d.find(old, r.at(0xE92E), r.at(0xEA01)); assert o > 0, old.hex()
        r.put(o - 16 + r.B, old, T(ja))
    # コードを 入れる 画面から もどると、命令が「CODE」を 1 字ずつ 書きなおす (LDA #字 / STA $2007 が 4 つ)。ここも かなに する
    for i, (old, new) in enumerate(zip(bytes.fromhex('4c4d4e4f'), T('コード '))): r.put(0x8E57 + i * 5, [0xA9, old, 0x8D, 0x07, 0x20], [0xA9, new, 0x8D, 0x07, 0x20])
    W = lambda t, sp=0: [sp if c == ' ' else en[c] for c in t]
    r.put(0xEA05, W('LEVEL'), J('ステージ ', 0x80)); r.put(0xEA0D, W('DONE'), J(' できた', 0x80)); r.put(0xEA16, W('TIME'), J(' じかん', 0x80))
    r.put(0x92B5, W('RESUME'), J('つづける  ')); r.put(0x92D1, W('RESTART'), J('やりなおす  ')); r.put(0x92ED, W('MAIN MENU'), J('メニューへ    '))
    r.put(0x9316, W('CODE'), J('コード '))
    def line(a, en_, ja):                                   # まん中の お知らせ。あきの タイル (0x00 と 0x80) は 元の まま
        o = r.at(a); old = r.d[o:o + len(en_)]; assert all(x in (0, 0x80) if c == ' ' else x == en[c] for x, c in zip(old, en_)), (en_, old.hex())
        j = J(ja); assert len(j) == len(en_), (ja, len(j), len(en_)); r.d[o:o + len(j)] = bytes(x or 0 for x in j)
    line(0xEDD3, ' ALL CONNECTED!', 'ぜんぶ つながった!'.center(15)); line(0xEE0C, 'CODE', 'コード ')
    line(0xEE65, 'TIME IS OUT!', 'じかんぎれ!'.center(12)); line(0xEE9C, 'GAME  OVER', 'ゲームオーバー'.center(10))
    # さいごの 画面: 1 行ずつ 出る (0 で くぎり)。ぜんぶの 長さは 元を こえない
    a, end = 0xE895, 0xE904; o = r.at(a); print('元の さいごの 文', r.d[o:r.at(end)].hex())
    out = b''.join(bytes([0xFE if x == 0 else x for x in J(t + ' ')]) + b'\0' for t in
                   ('おめでとう!', 'ぜんぶの コンピューターが', 'つながりました!', 'きみは LANマスターです!', 'あそんで くれて ありがとう!')) + b'\0'
    n = r.at(end) - o; assert len(out) <= n, (len(out), n); r.d[o:o + n] = out + b'\0' * (n - len(out))
    print('lan かな', len(r.tiles), 'のこり', len(free), tt); r.save()

# ---- Lawn Mower: 8x16 の 字
def lawn():
    r = Rom('lawn_mower', LW); free = [x for x in range(0x50, 0x5F) if x != 0x5C]; C = 16 + r.P; tl = {}
    # 1 行ごとの 色。字は 8x8 を たてに のばす。元の 字の しま もようと 影は、かなだと つぶれて 読めないので 白 1 色
    rows = [None, None, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, None, None]
    def glyph(c, t):
        g = font[c]; px = [[0] * 8 for _ in range(16)]; tall = [0, 0] + [g[i] for i in (0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 7, 7)] + [0, 0]
        on = lambda x, y: 0 <= x < 8 and 0 <= y < 16 and tall[y] >> (7 - x) & 1
        for y in range(16):
            for x in range(8): px[y][x] = rows[y] if on(x, y) else 1
        for half in (0, 1):
            o = C + (t + half * 16) * 16
            for y in range(8):
                v = px[half * 8 + y]; r.d[o + y] = sum((v[x] & 1) << (7 - x) for x in range(8)); r.d[o + 8 + y] = sum((v[x] >> 1) << (7 - x) for x in range(8))
    def J(t, sp):
        o = []
        for c in t:
            if c == ' ': o.append(sp); continue
            if c not in tl: tl[c] = free.pop(0); glyph(c, tl[c])
            o.append(tl[c])
        return o
    def two(a, b, old, ja, sp, sp2=None):
        old = bytes.fromhex(old); t = J(ja, None); r.put(a, old, [sp if x is None else x for x in t])
        r.put(b, [x + 16 if 0x50 <= x < 0x5F else x for x in old], [(sp if sp2 is None else sp2) if x is None else x + 16 for x in t])
    two(0xFF2A, 0xFF4A, '56555758', '  にわ', 0xA9); two(0xFF31, 0xFF51, '5d5e5b56', 'ガソリン', 0xA9); two(0xFF3E, 0xFF5E, '595a585b', ' できた', 0xA9)
    o = r.d.find(bytes.fromhex('5051525353'), r.at(0xD8F0), r.at(0xDBFD)); print('PRESS', r.d[o - 4:o + 60].hex()); r.press = o
    lawn_title(r, J); lawn_end(r); lawn_band(r, J, free); print('lawn かな', len(tl), 'のこり', len(free)); r.save()

def unrle(d, o):
    t = d[o]; i = o + 1; out = []; l = 0
    while True:
        b = d[i]; i += 1
        if b == t:
            n = d[i]; i += 1
            if n == 0: return out, i
            out += [l] * n
        else: out.append(b); l = b
def rle(out):
    t = next(x for x in range(256) if x not in out); r = bytearray([t]); i = 0
    while i < len(out):
        n = 1
        while i + n < len(out) and out[i + n] == out[i] and n < 255: n += 1
        r.append(out[i]); r += bytes([t, n - 1]) if n > 2 else bytes([out[i]] * (n - 1)); i += n
    return bytes(r) + bytes([t, 0])
def repack(r, a, end, out):
    b = rle(out); o = r.at(a); n = end - a; assert len(b) <= n, ('RLE が 長い', len(b), n); assert unrle(b, 0)[0] == out
    r.d[o:o + n] = b + b'\xff' * (n - len(b)); print(hex(a), 'RLE', len(b), '/', n)
def lawn_title(r, J):
    out, e = unrle(r.d, r.at(0xD8F0)); assert e == r.at(0xDBFD)
    sp = 0; t = J('スタート', sp)
    for c in range(11, 22): out[21 * 32 + c] = out[22 * 32 + c] = sp
    for i, x in enumerate(t): out[21 * 32 + 14 + i] = x; out[22 * 32 + 14 + i] = x + 16
    repack(r, 0xD8F0, 0xDBFD, out)
# さいごの「WELL DONE」の 花文字 → 「クリア」。タイル 1 つが 1 点 (花は 2x2 タイルの 絵なので、線は 2 点の 太さ)
FLOWER = ['''
..##... ..##... ..##### ..##### .##..## .##..## ##...## ##..##. ....##. ...##.. ...##.. ..##... .##.... .##....''', '''
##..##. ##..##. ##..##. ##..##. ##..##. ##..##. ##..##. ##..##. ....##. ....##. ...##.. ...##.. ..##... ..##...''', '''
####### ####### .....## .....## ..##.## ..####. ..##... ..##... ..##... ..##... .##.... .##.... ##..... ##.....''']
def lawn_end(r):
    out, e = unrle(r.d, r.at(0xF9F2)); assert e == r.at(0xFD52)
    flower = {0x88, 0x89, 0x98, 0x99}
    for y in range(3, 27):
        for x in range(2, 30):
            if out[y * 32 + x] in flower: out[y * 32 + x] = 0xFF
    col = {}                                                # (x, y) → 花の 色。もとと 同じく 1 字ごとに 色を かえる (0・3・1)
    for n, g in enumerate(FLOWER):
        for y, l in enumerate(g.split()):
            for x, v in enumerate(l):
                if v == '#': col[4 + n * 8 + x, 8 + y] = (0, 3, 1)[n]
    for x, y in col: out[y * 32 + x] = 0x88 + (x & 1) + 16 * (y & 1)
    for qy in range(2, 13):                                 # 色は 2x2 タイルごと。花の ない 所は 草の 色 (2)
        for qx in range(1, 15):
            f = [col[k] for a in (0, 1) for b in (0, 1) if (k := (qx * 2 + a, qy * 2 + b)) in col]; i = 960 + qy // 2 * 8 + qx // 2; sh = qx % 2 * 2 + qy % 2 * 4
            out[i] = out[i] & ~(3 << sh) | (f[0] if f else 2) << sh
    repack(r, 0xF9F2, 0xFD52, out)
# 面の まん中に 出る 帯 (LEVEL CLEAR! と OUT OF FUEL!)。帯は 16x16 の 組 (番号 0x16〜0x2D、0xFE09 から 5 バイトずつ: 色・左上・右上・左下・右下) を 16 こ × 3 段
# 「クリア!」は 8x8 の 字を 2 ばいに して かき、「ガソリンぎれ!」は 上の 行と 同じ 8x16 の 字で 書く
def lawn_band(r, J, spare):
    free = [*range(0x70, 0x80), 0x5F, 0x6F, *[x for y in spare for x in (y, y + 16)]]; C = 16 + r.P; blank = 0xAF; seen = {}; nxt = [0x19]
    def tile(px):                                           # px: 8 行、1 = 白 (3)、0 = 青 (1)
        k = bytes(px)
        if not any(k): return blank
        if k not in seen: seen[k] = t = free.pop(0); r.d[C + t * 16:C + t * 16 + 16] = b'\xff' * 8 + k
        return seen[k]
    def meta(tl, tr, bl, br):
        n = nxt[0]; nxt[0] += 1; assert n < 0x2E; o = r.at(0xFE09 + n * 5); r.d[o:o + 5] = bytes([0, tl, tr, bl, br]); return n
    def dbl(c):
        g = font[c]; w = [sum(3 << (14 - 2 * x) for x in range(8) if b >> (7 - x) & 1) for b in g]; rows = [v for v in w for _ in (0, 1)]
        return meta(tile([v >> 8 for v in rows[:8]]), tile([v & 255 for v in rows[:8]]), tile([v >> 8 for v in rows[8:]]), tile([v & 255 for v in rows[8:]]))
    big = [dbl(c) for c in 'クリア!']
    spare.clear()                                           # 帯で 使ったので、もう 字を 足せない
    def tall(c):                                            # ぎ・れ・! を 帯の のこりの タイルに 8x16 で かく (白 1 色)
        g = font[c]; rows = [0, 0] + [g[i] for i in (0, 1, 1, 2, 3, 3, 4, 5, 5, 6, 7, 7)] + [0, 0]; return tile(rows[:8]), tile(rows[8:])
    text = [tall(c) for c in 'ガソリンぎれ! '] if len(free) >= 14 else [(t, t + 16) for t in J('ガソリン', 0)] + [tall(c) for c in 'ぎれ! ']
    small = [meta(text[i][0], text[i + 1][0], text[i][1], text[i + 1][1]) for i in range(0, 8, 2)]
    for a, old, t in ((0xFF68, '17171a1d1f1d1a171a1a1d2326281717', big), (0xFF98, '17171f1f2b171f1d171d1f1d1a281717', small)):
        assert r.d[r.at(a + 16):r.at(a + 32)].hex() == old; r.d[r.at(a):r.at(a + 48)] = bytes([0x16] * 16 + [0x17] * 6 + t + [0x17] * 6 + [0x18] * 16)
    print('帯の タイル のこり', len(free), '組', hex(nxt[0]))
# 元の ROM の MD5 (作者の サイトの 版)
ZS, LM, LW = 'c639bd1a3bec2cf6e995c3c0a795fb69', '84c63d46b8da0537f2481f69a06e5197', '7bb697f710354e1fd9a3a7a91135b461'
zooming(); lan(); lawn()
