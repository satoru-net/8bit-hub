# Gruniożerca (Łukasz Kur・Ryszard Brzukała、The Unlicense。おんがく: Ozzed、CC BY-SA 3.0) の
# ポーランド語の 文字を 日本語に 差しかえる (非公式)。元の ROM だけを 読む。
# リポジトリ (arhneu/gruniozerca) の 持ち主 Arkadiusz Kamiński さんから 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 gruniozerca_ja.py [out.nes]
#
# しくみ
#  - 文は 「PPU の 場所 (2 バイト), 長さ, タイル番号 …, 255」 の 形 (putinbuff 用)。字の タイルは ASCII - 54、空白は 0。
#    どの 文も 同じ 場所・同じ 長さの まま かなの タイル番号に 書きかえる (足りない ぶんは 空白で うめる)。
#    NMI で 送る 量が 元と 同じなので、時間の ながれも 元と 同じ
#  - 題の 画面の 名前表 (Title.nam、そのまま 1024 バイト) の 「EMUNES.PL DLA / GRAMYTATYWNIE」を 書きかえ、
#    「にほんごばん (ひこうしき)」を 足す
#  - 新しい 記録の 画面の 大きな 字 「NOWY GRUNIOREKORD」 (ポーランド語) は、大きな かな 「しんきろく!」 (16x16、
#    元の 字と 同じ ふちどりの 形) に する。NOWY の ところは 空白に する (長さは 同じ)
#  - かなの 字形 (美咲フォント 8x8) は、パターン表 0 の 空いて いる タイル ($B1〜) に 置く。英字・数字・記号は 元の 字を 使う
#  - かんたんな 英語 (PRESS START・HI-SCORE・GAME OVER) と、ロゴ (GRUNIOŻERCA)、名前 (ŁUKASZ KUR、RYSZARD BRZUKAŁA、
#    EMUNES.PL 2016、OZZED、ARCHON・GREM・QZAK)、CC BY-SA 3.0 は そのまま。おんがくの データは 1 バイトも 変えない
#  - 新しい 記録の 画面の ふきだし 「MLEM!」 (スプライトの 絵) は 「ペロッ!」に 描きなおす
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'grunio.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'gruniozerca_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '5651506f011490c3b4844c75bef5f304', '元の ROM が ちがう'
O = bytes(d)                                   # 元の まま (確かめ用)
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (表 0: 背景・スプライト)
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (asm6 の ソース main.asm と くらべて 確かめた もの) ----------
TITLENT = 0x8004                               # Titlent (Title.nam)。その あと gameplay.nam、おんがく 5 曲
MUS0, MUS1 = 0x8804, 0x8804 + sum(os.path.getsize(os.path.join(HERE, '..', 'original', 'Muzyka', f))
                                    for f in ('title.mus', 'over.mus', 'ingame.mus', 'empty.mus', 'ropejump.mus'))
ENG0, ENG1 = 0xc000, 0xc000 + os.path.getsize(os.path.join(HERE, '..', 'original', 'Muzyka', 'Engine.bin'))
assert d[off(TITLENT):off(TITLENT) + 1024] == open(os.path.join(HERE, '..', 'original', 'Gfx', 'nam', 'Title.nam'), 'rb').read()

# ---------- かなの タイル ----------
empty = lambda t: not any(d[C + t * 16:C + t * 16 + 16])
FREE = [t for t in range(0xb1, 0x100) if empty(t)]
SYM = {' ': 0, '!': 0x25, '.': 0x2b, ':': 0x2c, ',': 0xa4, '-': 0x6f}
TILES = {}
def newtile(p0, p1):
    assert FREE, 'タイルが 足りない'
    t = FREE.pop(0); d[C + t * 16:C + t * 16 + 8] = bytes(p0); d[C + t * 16 + 8:C + t * 16 + 16] = bytes(p1); return t
def tile(c):
    if c in SYM: return SYM[c]
    if 'A' <= c <= 'Z': return ord(c) - 54     # 元の 英字 (タイル = ASCII - 54)
    if '0' <= c <= '9': return ord(c) - 47     # 元の 数字 (0 = タイル 1)
    if c not in TILES: TILES[c] = newtile(FONT[c], FONT[c])     # 元の 字と 同じ 色 3
    return TILES[c]
tiles = lambda s: bytes(tile(c) for c in s)
def enc(s): assert s.isascii(); return tiles(s)        # 元の ゲームの 字の ならび (英字・数字・記号)

# ---------- 1. 文 (同じ 長さで 書きかえ) ----------
def restr(ppu, old, new, left=None):
    ob = enc(old) if isinstance(old, str) else old     # 「Ł」 ($2D) は bytes で 足す
    key = bytes([ppu >> 8, ppu & 255, len(ob)]) + ob
    i = d.find(key, P, C); assert i > 0 and d.find(key, i + 1, C) < 0, old
    assert len(new) <= len(ob), (old, new)
    if left is None: left = (len(ob) - len(new)) // 2
    d[i + 3:i + 3 + len(ob)] = tiles(' ' * left + new + ' ' * (len(ob) - len(new) - left))
# 題の 画面
restr(0x2244, 'EDYCJA ULTRA LIMITOWANA', 'ウルトラ げんていばん')
restr(0x22a6, 'DOBRE SERCE OKAZALI:', 'やさしい こころの ひとたち:', left=0)
restr(0x22e6, 'ARCHON, GREM I QZAK', 'ARCHON, GREM と QZAK')
# ゲーム
restr(0x214c, 'PAUZA', 'ポーズ')            # 消す 方 (pauseoffbuff) も 5 字なので 同じ
# 新しい 記録
restr(0x208a, 'GRATULACJE!', 'おめでとう!', left=2)
# つくった 人の 画面 (名前・EMUNES.PL 2016・OZZED は そのまま)
restr(0x248c, 'AUTORZY:', 'つくった ひと:')
restr(0x2626, enc('MUZYKE SKOMPONOWA') + bytes([0x2d]) + enc(':'), 'きょくを つくった ひと:', left=4)
restr(0x26a5, 'NA LICENCJI CC BY-SA 3.0', 'CC BY-SA 3.0 ライセンス')

# ---------- 2. 題の 画面の 名前表 ----------
NT = off(TITLENT)
def nt(r, c0, s, clear=None):
    if clear:
        for c in range(clear[0], clear[1] + 1): d[NT + r * 32 + c] = 0
    d[NT + r * 32 + c0:NT + r * 32 + c0 + len(s)] = tiles(s)
assert d[NT + 4 * 32 + 9:NT + 4 * 32 + 22] == enc('EMUNES.PL DLA')
assert d[NT + 5 * 32 + 9:NT + 5 * 32 + 22] == enc('GRAMYTATYWNIE')
nt(4, 9, 'EMUNES.PL から', clear=(9, 21))
nt(5, 9, 'GRAMYTATYWNIE へ')
assert not any(d[NT + 12 * 32:NT + 13 * 32])           # 行 12 (ロゴと PRESS START の 間) は 空き。いろは パレット 0
s = 'にほんごばん (ひこうしき)'; nt(12, (32 - len(s)) // 2, s)

# ---------- 3. 大きな 字 「しんきろく!」 ----------
def big(c):                                    # 8x8 を 2 ばいに して、元の ロゴと 同じく 中を 色 1、ふちを 色 2 に する
    g = FONT[c]; body = set()
    for y in range(8):
        for x in range(8):
            if g[y] >> (7 - x) & 1: body |= {(2 * x + i, 2 * y + j) for i in (0, 1) for j in (0, 1)}
    xs = [p[0] for p in body]; ys = [p[1] for p in body]
    dx = (16 - (max(xs) - min(xs) + 1)) // 2 - min(xs); dy = (16 - (max(ys) - min(ys) + 1)) // 2 - min(ys)
    body = {(x + dx, y + dy) for x, y in body}
    edge = {(x + i, y + j) for x, y in body for i in (-1, 0, 1) for j in (-1, 0, 1)} - body
    q = []
    for ty in (0, 1):
        for tx in (0, 1):
            p0 = [0] * 8; p1 = [0] * 8
            for y in range(8):
                for x in range(8):
                    pt = (tx * 8 + x, ty * 8 + y)
                    if pt in body: p0[y] |= 0x80 >> x
                    elif pt in edge: p1[y] |= 0x80 >> x
            q.append(newtile(p0, p1) if any(p0) or any(p1) else 0)
    return q                                   # 左上・右上・左下・右下
BIG = 'しんきろく!'
row0 = [0]; row1 = [0]
for c in BIG:
    a, b, e, f = big(c); row0 += [a, b]; row1 += [e, f]
row0 += [0]; row1 += [0]
def rebuf(ppu, ob, nb):
    key = bytes([ppu >> 8, ppu & 255, len(ob)]) + bytes(ob)
    i = d.find(key, P, C); assert i > 0 and d.find(key, i + 1, C) < 0, hex(ppu)
    assert len(nb) == len(ob); d[i + 3:i + 3 + len(ob)] = bytes(nb)
rebuf(0x2129, [0x5a, 0x5c, 0x5e, 0x60, 0x62, 0x6d, 0x5c, 0x67, 0xa5, 0x6d, 0x5c, 0xa6, 0xa9, 0xa9], row0)   # GRUNIOREKORD (上)
rebuf(0x2149, [0x5b, 0x5d, 0x5f, 0x61, 0x63, 0x6e, 0x5d, 0x68, 0xa7, 0x6e, 0x5d, 0xa8, 0xaa, 0xaa], row1)   # GRUNIOREKORD (下)
rebuf(0x20cd, [0x60, 0x6d, 0xab, 0xac, 0xad], [0] * 5)                                                     # NOWY (上)
rebuf(0x20ed, [0x61, 0x6e, 0xae, 0xaf, 0xb0], [0] * 5)                                                     # NOWY (下)

# ---------- 4. ふきだしの 「MLEM!」 (なめる 音) を 「ペロッ!」に ----------
# スプライト smlem の 2 だん目の タイル ($7F $8D $8E $8F $9E、ほかでは 使わない)。中は 色 2、字は 色 3。
# いちばん 上の 行は ふきだしの ふちなので そのまま、1〜7 行に かなを 書く
BUB = [0x7f, 0x8d, 0x8e, 0x8f, 0x9e]
assert d[C + 0x7f * 16 + 1] == 0x11 and d[C + 0x7f * 16 + 9] == 0xff   # 「M」の 1 行目 (22232223)
px = [[2] * 40 for _ in range(7)]
for i, c in enumerate('ペロッ!'):
    g = FONT[c]
    for y in range(7):
        for x in range(8):
            if g[y] >> (7 - x) & 1: px[y][4 + i * 8 + x] = 3
for k, t in enumerate(BUB):
    for y in range(7):
        b0 = b1 = 0
        for x in range(8):
            v = px[y][k * 8 + x]; b0 |= (v & 1) << (7 - x); b1 |= (v >> 1) << (7 - x)
        d[C + t * 16 + 1 + y] = b0; d[C + t * 16 + 9 + y] = b1

# ---------- 確かめ: おんがくと コードは 元の まま ----------
assert d[off(MUS0):off(MUS1)] == O[off(MUS0):off(MUS1)] and d[off(ENG0):off(ENG1)] == O[off(ENG0):off(ENG1)]
assert d[:P] == O[:P] and len(d) == len(O)
open(OUT, 'wb').write(d)
print('かな %d 字 / のこり %d タイル' % (len(TILES), len(FREE)))
