# openNES Pong (Sebastian Dine、zlib) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 日本語版の 許可を もらった。
# usage: python3 openpong_ja.py [out.nes]
#
# しくみ
#  - 画面 (題・ゲーム・かち) の 名前表は ROM に RLE (Shiru の NES Screen Tool の 形) で 入って いる。
#    ほどいて 英語の 文字を かなに 書きかえ、RLE に もどす。元の 場所に 入らない ときは、
#    PRG の 空き ($F000〜、0 で うまって いる) に 置いて、lda #< / ldx #> の ポインタを 直す
#  - かなの 字形 (美咲フォント 8x8) は、背景の パターン表 ($1000〜) の 空いて いる タイル ($C0〜) に 置く。
#    英字・数字・記号は 元の ゲームの 字を そのまま 使う
#  - かちの 画面の 「A」「B」は 元の コードが 行 11 列 16 に 書くので、その 前後に かなを ならべる
#  - ロゴ (openNES PONG) と 「Sebastian Dine,2017」は そのまま。題の 画面に 「にほんごばん (ひこうしき)」を 足す
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'openpong.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'openpong_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'd38c1ff2e7ed9979f93b04efa7541aa6', '元の ROM が ちがう'
P, C = 16, 16 + 0x4000                        # NROM-128: PRG 16K ($C000〜)、CHR 8K (0〜: スプライト、$1000〜: 背景)
off = lambda a: a - 0xc000 + P
BGT = C + 0x1000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- RLE ----------
def unrle(a):
    i = off(a); tag = d[i]; i += 1; o = bytearray(); last = 0
    while True:
        b = d[i]; i += 1
        if b != tag: o.append(b); last = b; continue
        n = d[i]; i += 1
        if n == 0: assert len(o) == 1024; return o, i - off(a)
        o += bytes([last]) * n
def rle(n):
    tag = min(set(range(256)) - set(n)); o = bytearray([tag]); i = 0
    while i < len(n):
        k = 1
        while i + k < len(n) and n[i + k] == n[i]: k += 1
        o.append(n[i]); r = k - 1
        while r > 0:
            m = min(r, 255)
            if m == 1: o.append(n[i])
            else: o += bytes([tag, m])
            r -= m
        i += k
    return bytes(o + bytes([tag, 0]))
FREE_PRG = [off(0xf000), off(0xfffa)]          # PRG の 空き
assert not any(d[FREE_PRG[0]:FREE_PRG[1]])
def store(a, nam):                             # 名前表を もどす。ポインタは lda #<a / ldx #>a
    _, ol = unrle(a); nb = rle(nam)
    if len(nb) <= ol: d[off(a):off(a) + len(nb)] = nb; return
    refs = [i for i in range(P, C) if d[i:i + 4] == bytes([0xa9, a & 255, 0xa2, a >> 8])]
    assert len(refs) == 1, hex(a)
    b = FREE_PRG[0]; FREE_PRG[0] += len(nb); assert FREE_PRG[0] <= FREE_PRG[1]
    d[b:b + len(nb)] = nb; na = b - P + 0xc000; d[refs[0] + 1] = na & 255; d[refs[0] + 3] = na >> 8

# ---------- かなの タイル ----------
TILES = {}
FREE = [t for t in range(0xc0, 0x100) if not any(d[BGT + t * 16:BGT + t * 16 + 16])]
def tile(c):
    if c == ' ': return 0x00
    if ord(c) < 0x7f and any(d[BGT + (ord(c) - 0x20) * 16:BGT + (ord(c) - 0x20) * 16 + 16]):
        return ord(c) - 0x20                   # 元の 英字・数字・記号 (タイル = ASCII - $20)
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[c] = t; a = BGT + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])     # 元の 字と 同じ 色 3
    return TILES[c]
def text(nam, r, c0, s, clear=None):          # clear: (列 c0, c1) を 先に 消す
    if clear:
        for c in range(clear[0], clear[1] + 1): nam[r * 32 + c] = 0
    for i, c in enumerate(s): nam[r * 32 + c0 + i] = tile(c)
def center(nam, r, s): text(nam, r, (32 - len(s)) // 2, s)

MENU, OVER, GAME = 0xd534, 0xd457, 0xd491
# ---------- 1. 題の 画面 ----------
n, _ = unrle(MENU)
assert bytes(n[15 * 32 + 6:15 * 32 + 22]) == bytes(ord(c) - 0x20 if c != ' ' else 0 for c in 'Player A vs. CPU')
text(n, 15, 6, 'プレイヤーA たい CPU', clear=(6, 26))           # 列 6 から (左の ●が えらぶ しるし)
text(n, 17, 6, 'プレイヤーA たい プレイヤーB', clear=(6, 26))
center(n, 23, 'にほんごばん (ひこうしき)')
store(MENU, n)
# ---------- 2. ゲームの 上の 帯 (点数は 列 12〜13 と 28〜29 に 元の コードが 書く) ----------
n, _ = unrle(GAME)
assert bytes(n[2 * 32 + 2:2 * 32 + 11]) == bytes(ord(c) - 0x20 if c != ' ' else 0 for c in 'PLAYER A:')
text(n, 2, 4, 'プレイヤーA:', clear=(2, 10))
text(n, 2, 20, 'プレイヤーB:', clear=(18, 26))
store(GAME, n)
# ---------- 3. かちの 画面 (列 16 の タイル $20 に 元の コードが A か B を 書く) ----------
n, _ = unrle(OVER)
assert n[11 * 32 + 16] == 0x20 and bytes(n[11 * 32 + 9:11 * 32 + 15]) == bytes(ord(c) - 0x20 for c in 'PLAYER')
text(n, 11, 11, 'プレイヤー', clear=(9, 22))
n[11 * 32 + 16] = 0x20
text(n, 11, 17, 'の かち!')
store(OVER, n)

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), FREE_PRG[0] - off(0xf000)))
