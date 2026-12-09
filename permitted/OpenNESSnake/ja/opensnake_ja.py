# openNES Snake (Sebastian Dine、zlib) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 日本語版の 許可を もらった。
# usage: python3 opensnake_ja.py [out.nes]
#
# しくみ
#  - 画面 (題・5 つの ステージ・ゲームオーバー) の 名前表は ROM に RLE (Shiru の NES Screen Tool の 形) で 入って いる。
#    ほどいて 英語の 文字を かなに 書きかえ、RLE に もどす。元の 場所に 入らない ときは、
#    PRG の 空き ($F000〜、0 で うまって いる) に 置いて、名前表の ポインタの 表 (levelList、$E5CE) を 直す
#  - かなの 字形 (美咲フォント 8x8) は、パターン表 (背景と スプライトで 同じ $0000〜) の 空いて いる タイル ($A0〜) に 置く。
#    英字・数字・記号は 元の ゲームの 字を そのまま 使う
#  - 点数は 元の コードが 書く (ステージ: 行 1 列 7〜9、ゲームオーバー: 行 10 列 16〜18) ので、その 左に 「スコア:」を 書く
#  - 「PAUSE」は 5 つの スプライト。タイルの 番号だけ かえて 「 ポーズ 」に する (場所は そのまま)
#  - ステージの 名前表は 元の コードが 当たり判定にも 読む (map[])。行 1 の 文字は かべ ($43,$44)・からだ ($40) では ないので 動きは かわらない
#  - ロゴ (openNES SNAKE) と 「SEBASTIAN DINE,2016-2017」は そのまま。題の 画面に 「にほんごばん (ひこうしき)」を 足す
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'opensnake.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'opensnake_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'e52fe3cfd2c2c69382a601bc9b33956d', '元の ROM が ちがう'
P, C = 16, 16 + 0x4000                        # NROM-128: PRG 16K ($C000〜)、CHR 8K (背景も スプライトも $0000〜 を 使う)
off = lambda a: a - 0xc000 + P
BGT = C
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
LIST = off(0xe5ce)                             # levelList: ステージ 1〜5、ゲームオーバー、題 の 名前表の ポインタ
NAMS = [d[LIST + 2 * i] | d[LIST + 2 * i + 1] << 8 for i in range(7)]
assert NAMS == [0xdd91, 0xde43, 0xdf55, 0xe0c0, 0xe23f, 0xe43e, 0xe479]
def store(k, nam):                             # k 番めの 名前表を もどす
    a = NAMS[k]; _, ol = unrle(a); nb = rle(nam)
    if len(nb) <= ol: d[off(a):off(a) + len(nb)] = nb; return
    b = FREE_PRG[0]; FREE_PRG[0] += len(nb); assert FREE_PRG[0] <= FREE_PRG[1]
    d[b:b + len(nb)] = nb; na = b - P + 0xc000; d[LIST + 2 * k] = na & 255; d[LIST + 2 * k + 1] = na >> 8

# ---------- かなの タイル ----------
TILES = {}
USED = set()                                   # どれかの 画面で 使う タイル
for a in NAMS: USED |= set(unrle(a)[0][:960])
FREE = [t for t in range(0xa0, 0x100) if t not in USED and not any(d[BGT + t * 16:BGT + t * 16 + 16])]
def tile(c):
    if c == ' ': return 0x00
    if ord(c) < 0x7f and any(d[BGT + (ord(c) - 0x20) * 16:BGT + (ord(c) - 0x20) * 16 + 16]):
        return ord(c) - 0x20                   # 元の 英字・数字・記号 (タイル = ASCII - $20)
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[c] = t; a = BGT + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)          # 元の 字と 同じ 色 1
    return TILES[c]
def text(nam, r, c0, s, clear=None):          # clear: (列 c0, c1) を 先に 消す
    if clear:
        for c in range(clear[0], clear[1] + 1): nam[r * 32 + c] = 0
    for i, c in enumerate(s): nam[r * 32 + c0 + i] = tile(c)
def center(nam, r, s): text(nam, r, (32 - len(s)) // 2, s)

def asc(s): return bytes(ord(c) - 0x20 if c != ' ' else 0 for c in s)
# ---------- 1. 題の 画面 ----------
n, _ = unrle(NAMS[6])
assert bytes(n[15 * 32 + 10:15 * 32 + 21]) == asc('PRESS START')
text(n, 15, 11, 'スタートを おしてね', clear=(10, 20))
center(n, 20, 'にほんごばん (ひこうしき)')
store(6, n)
# ---------- 2. ステージ 1〜5 の 上の 行 (SCORE:000/010) ----------
for k in range(5):
    n, _ = unrle(NAMS[k])
    assert bytes(n[32 + 1:32 + 7]) == asc('SCORE:')
    text(n, 1, 3, 'スコア:', clear=(1, 6))
    store(k, n)
# ---------- 3. ゲームオーバー ----------
n, _ = unrle(NAMS[5])
assert bytes(n[7 * 32 + 10:7 * 32 + 19]) == asc('GAME OVER') and bytes(n[10 * 32 + 10:10 * 32 + 16]) == asc('SCORE:')
assert bytes(n[13 * 32 + 5:13 * 32 + 28]) == asc('PRESS START TO CONTINUE')
text(n, 7, 11, 'ゲームオーバー', clear=(10, 18))
text(n, 10, 12, 'スコア:', clear=(10, 15))
text(n, 13, 9, 'スタートで もういちど', clear=(5, 27))
store(5, n)
# ---------- 4. PAUSE (スプライト) ----------
PA = off(0xda16)                               # draw_pause_screen の oam_spr を 5 回 よぶ ところ
w = [i for i in range(PA, PA + 0x90) if d[i] == 0xa9 and d[i + 2:i + 5] == bytes([0x88, 0x91, 0x49]) and d[i + 5:i + 7] == bytes([0xa9, 0x03])]
assert [d[i + 1] for i in w] == [0x30, 0x21, 0x35, 0x33, 0x25], [hex(d[i + 1]) for i in w]     # P A U S E
for i, c in zip(w, ' ポーズ '): d[i + 1] = tile(c)

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), FREE_PRG[0] - off(0xf000)))
