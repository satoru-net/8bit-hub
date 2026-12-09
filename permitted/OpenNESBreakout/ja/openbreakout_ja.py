# openNES Breakout (Sebastian Dine、zlib) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 日本語版の 許可を もらった。
# usage: python3 openbreakout_ja.py [out.nes]
#
# しくみ
#  - 画面 (題・ささげる 言葉・ゲーム・ゲームオーバー) の 名前表は ROM に RLE (Shiru の NES Screen Tool の 形) で 入って いる。
#    ほどいて 英語の 文字を かなに 書きかえ、RLE に もどす。元の 場所に 入らない ときは、
#    PRG の 空き ($F000〜、0 で うまって いる) に 置いて、lda #< / ldx #> の ポインタを 直す
#  - かなの 字形 (美咲フォント 8x8) は、背景の パターン表 ($1000〜) の 空いて いて どの 画面でも 使わない タイル ($C0〜) に 置く。
#    英字・数字・記号は 元の ゲームの 字を そのまま 使う
#  - 点数は 元の コードが 書く (ゲーム: 行 2 列 9〜11、ゲームオーバー: 行 12 列 17〜19) ので、その 左に 「スコア」を 書く
#  - ロゴ (openNES BREAKOUT) と 「Sebastian Dine,2017」は そのまま。題の 画面に 「にほんごばん (ひこうしき)」を 足す
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'openbreakout.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'openbreakout_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'deb6b95a36ac132af913c6cf6ad30d04', '元の ROM が ちがう'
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
USED = set()                                   # どれかの 画面で 使う タイル
for a in (0xd481, 0xd731, 0xd5a6, 0xd6fa): USED |= set(unrle(a)[0][:960])
FREE = [t for t in range(0xc0, 0x100) if t not in USED and not any(d[BGT + t * 16:BGT + t * 16 + 16])]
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

MENU, CREDITS, GAME, OVER = 0xd481, 0xd731, 0xd5a6, 0xd6fa
def asc(s): return bytes(ord(c) - 0x20 if c != ' ' else 0 for c in s)
# ---------- 1. 題の 画面 ----------
n, _ = unrle(MENU)
assert bytes(n[16 * 32 + 10:16 * 32 + 21]) == asc('PRESS START')
text(n, 16, 11, 'スタートを おしてね', clear=(10, 20))
center(n, 20, 'にほんごばん (ひこうしき)')
store(MENU, n)
# ---------- 2. はじめの 画面 (in honor of Steve Jobs, Steve Wozniak & Nolan Bushnell) ----------
n, _ = unrle(CREDITS)
assert bytes(n[5 * 32 + 10:5 * 32 + 21]) == asc('in honor of') and bytes(n[14 * 32 + 10:14 * 32 + 24]) == asc('Nolan Bushnell')
for r in range(4, 16):
    for c in range(32): n[r * 32 + c] = 0
center(n, 6, 'スティーブ・ジョブズ')
center(n, 8, 'スティーブ・ウォズニアック')
center(n, 10, 'ノーラン・ブッシュネル')
center(n, 13, 'この 3にんに けいいを こめて')
store(CREDITS, n)
# ---------- 3. ゲームの 上の 帯 ----------
n, _ = unrle(GAME)
assert bytes(n[2 * 32 + 2:2 * 32 + 8]) == asc('SCORE:')
text(n, 2, 4, 'スコア:', clear=(2, 7))
store(GAME, n)
# ---------- 4. ゲームオーバー ----------
n, _ = unrle(OVER)
assert bytes(n[10 * 32 + 11:10 * 32 + 21]) == asc('GAME OVER!') and bytes(n[12 * 32 + 11:12 * 32 + 16]) == asc('SCORE')
text(n, 10, 12, 'ゲームオーバー!', clear=(11, 20))
text(n, 12, 13, 'スコア', clear=(11, 15))
store(OVER, n)

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), FREE_PRG[0] - off(0xf000)))
