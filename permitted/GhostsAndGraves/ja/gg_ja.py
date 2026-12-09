# Ghosts And Graves (Anthony Bongers、Unlicense / パブリックドメイン) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳・改変の 許可を もらった。
# usage: python3 gg_ja.py [out.nes]   (確かめ用の 絵 gg_check.png も 出す)
#
# しくみ
#  - 遊び方の 14 ページと 全面クリアの 画面: 名前表 (RLE) を ほどいて、英語の 8x16 文字を 消し、
#    かな (美咲フォント 8x8) を 1 行 おきに 書いて、RLE に もどす。長く なったら PRG の 空き ($F7C7〜) に 置いて ポインタを 直す
#  - 英語の 文字の タイル (A〜Z) は もう 使わないので、かなの タイルに 使う
#  - End / Time / World / TUTORIAL / GREAT / TIME UP は 絵なので、同じ 大きさの 絵を かなで 描きなおす
#  - 題の 画面は 文字を 書く 場所が ないので、TitleInit の jsr DrawTitleText を 空きの 小さな 手続きに 向けて、
#    下に 「にほんごばん (ひこうしき)」を 書く。題の 絵の 白い タイルを かなに 使い、その 場所は タイル 0 で うめなおす
import sys, json, hashlib, subprocess
import os
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'ghostsgraves.nes')   # 元の ROM (release 1.0.3)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'ghostsgraves_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'c4c595891e98a420384c9a45e711a392', '元の ROM が ちがう (release 1.0.3 の もの)'
P, C = 16, 16 + 0x8000                     # PRG 32K (CNROM)、CHR 8K × 5 (0 ロゴ, 1 題, 2 遊び方, 3 面えらび, 4 ゲーム)
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))   # かなの 字形 (美咲フォント 8x8)
cpu = lambda off: 0x8000 + off - P
off = lambda a: a - 0x8000 + P

def chr_at(bank, table, t): return C + bank * 0x2000 + table * 0x1000 + t * 16
def put_tile(bank, table, t, pix):          # pix: 64 個の 色番号 (0〜3)
    a = chr_at(bank, table, t)
    for y in range(8):
        p0 = p1 = 0
        for x in range(8):
            v = pix[y * 8 + x]; p0 |= (v & 1) << (7 - x); p1 |= (v >> 1) << (7 - x)
        d[a + y] = p0; d[a + 8 + y] = p1
def glyph(c): return [[(FONT[c][y] >> (7 - x)) & 1 for x in range(8)] for y in range(8)]

# ---------- 1. 名前表 (RLE) ----------
def unrle(a):
    o = bytearray(); i = off(a)
    while d[i]: o += bytes([d[i + 1]]) * d[i]; i += 2
    assert len(o) == 1024; return o, i + 1 - off(a)
def rle(n):
    o = bytearray(); i = 0
    while i < len(n):
        k = 1
        while i + k < len(n) and n[i + k] == n[i] and k < 255: k += 1
        o += bytes([k, n[i]]); i += k
    return bytes(o + b'\0')
FREE = [off(0xf7c7), off(0xfffa)]           # PRG の 空き (0 で うまって いる)
assert not any(d[FREE[0]:FREE[1]])
def alloc(n):
    a = FREE[0]; FREE[0] += n; assert FREE[0] <= FREE[1], 'PRG の 空きが 足りない'; return a
LOADBG = 0x809b                              # LoadBackgroundRLE
# 名前 → ldx #< / ldy #> の 命令の 場所
PTR = {'tutorial_%d' % (i + 1): 0xc6bf + 8 * i for i in range(14)}; PTR['gamecomplete'] = 0xc50d
def ptr(name):
    i = off(PTR[name]); assert d[i] == 0xa2 and d[i + 2] == 0xa0 and d[i + 4:i + 7] == bytes([0x20, LOADBG & 255, LOADBG >> 8]), name
    return i, d[i + 1] | d[i + 3] << 8
def store(name, nam):
    i, a = ptr(name); _, ol = unrle(a); nb = rle(nam); assert unrle_bytes(nb) == nam
    if len(nb) <= ol: d[off(a):off(a) + ol] = nb + bytes(ol - len(nb))
    else:
        b = alloc(len(nb)); d[b:b + len(nb)] = nb; na = cpu(b); d[i + 1] = na & 255; d[i + 3] = na >> 8
def unrle_bytes(b):
    o = bytearray(); i = 0
    while b[i]: o += bytes([b[i + 1]]) * b[i]; i += 2
    return o

# ---------- 2. 遊び方の 文 (CHR 2 の 表 0、文字は 色 0、地は 色 2) ----------
BG = 0x14                                    # 地の タイル
OLD_FONT = set(range(0xa0, 0xe0))            # 英語の 8x16 文字 (上 a0-cf / 下 b0-df) と 「.」「:」 など
PAGES = {
 'tutorial_1': ["ようこそ！", "", "これから この ゲームの", "ルールを せつめい します。"],
 'tutorial_2': ["ますの なかに おはかが あります。", "おはか 1 つに つき おばけが", "1 ぴき います。", "おばけは おはかの となりに", "おきます。"],
 'tutorial_3': ["まわりの すうじは、その よこの", "れつ または たての れつに", "おばけが なんびき いるかを", "あらわして います。"],
 'tutorial_4': ["おばけは じぶんの おはかの", "うえ・した・ひだり・みぎの", "どれかの ますに います。", "", "ななめには いません。"],
 'tutorial_5': ["おばけどうしは となりあいません。", "", "ななめでも くっつきません。"],
 'tutorial_6': ["A ボタンで ますを ほります。", "1 かい ほると 「なにも ない」の", "しるしが つきます。", "もう 1 かい ほると", "おばけを おけます。"],
 'tutorial_7': ["「なにも ない」の しるしは", "つけなくても かまいません。", "でも おばけが いない ますを", "おぼえて おくのに べんりです。"],
 'tutorial_8': ["おはかで A ボタンを おすと", "やじるしが でて おばけを さします。", "どの おはかが どの おばけの", "ものか わかりやすく なります。"],
 'tutorial_9': ["とちゅうで セレクトを おすと", "その めんを ぬけます。", "", "その めんは さいしょから", "やりなおしに なります。"],
 'tutorial_10': ["とくべつな めんも あります。", "どの ワールドも いちばん したの", "れつが とくべつな めんです。", "なにが とくべつかは うえの", "しるしで わかります。"],
 'tutorial_11': ["おばけの しるしの めんは", "「はずかしがりや」の めんです。", "", "いくつかの れつで おばけの", "かずが かくれて います。"],
 'tutorial_12': ["シャベルの しるしの めんは", "「シャベル なし」の めんです。", "", "ほって 「なにも ない」の", "しるしを つける ことが", "できません。"],
 'tutorial_13': ["すなどけいの しるしの めんは", "「タイムアタック」の めんです。", "", "じかんぎれに なる まえに", "クリア しよう！"],
 'tutorial_14': ["あそんで くれて ありがとう！", "", "この ゲームに ついて くわしくは", "bongers.ca を みてね。"],
 'gamecomplete': ["ぜんぶ クリア しました！", "", "あそんで くれて", "ほんとうに ありがとう！"],
}
W, TOP, BOT = 28, 16, 28                     # 1 行 28 字 (列 2〜29)、行 16〜28 を 書きなおす
pages = {k: bytearray(unrle(ptr(k)[1])[0]) for k in PAGES}
used = set()
for k, n in pages.items():
    for r in list(range(0, 20)) + list(range(28, 32)):
        if r < 30: used |= set(n[r * 32:r * 32 + 32])
    assert all(n[r * 32 + c] in OLD_FONT | {BG} for r in range(20, 28) for c in range(32)), k   # 行 20〜27 は 文字だけ
    assert all(n[r * 32 + c] in (BG, 0xcc) for r in list(range(16, 20)) + [28, 29] for c in range(32)), k
assert not (used & OLD_FONT)
# 使える タイル: 英語の 文字の 場所 → まだ 足りなければ どの 画面でも 使って いない 空の タイル
spare = [t for t in range(256) if t not in used and t not in OLD_FONT and t != BG and not any(d[chr_at(2, 0, t):chr_at(2, 0, t) + 16])]
FREE2 = sorted(OLD_FONT) + spare
KANA2 = {}
def t2(c):
    if c == ' ': return BG
    if c not in KANA2:
        assert FREE2, '遊び方の バンクの タイルが 足りない'
        t = FREE2.pop(0); KANA2[c] = t; g = glyph(c)
        put_tile(2, 0, t, [0 if g[y][x] else 2 for y in range(8) for x in range(8)])
    return KANA2[c]
for k, lines in PAGES.items():
    n = pages[k]
    for r in range(TOP, BOT + 1): n[r * 32:r * 32 + 32] = bytes([BG]) * 32
    r0 = 23 - len(lines)                     # まん中 (行 22) に そろえる。行と 行の あいだは 1 行 あける
    for j, s in enumerate(lines):
        assert len(s) <= W, (k, s, len(s)); r = r0 + 2 * j
        n[r * 32 + 2:r * 32 + 2 + len(s)] = bytes(t2(c) for c in s)
    store(k, n)

# ---------- 3. 絵の 文字 (End / Time / World / TUTORIAL) ----------
def label(bank, rows, text, fg, bg, tall=True, bold=True):
    """rows: タイル番号の 行 (上から)。その 大きさの 絵に text を まん中に 描く。
    bold: 右に 1 ドット ふとらせる (すぐ 右が あいて いる ときだけ。だく点が つぶれない ように)"""
    w = len(rows[0]) * 8; h = len(rows) * 8
    cw = 9 if bold else 8
    img = [[bg] * w for _ in range(h)]
    tw = len(text) * cw - (cw - 8); x0 = (w - tw) // 2
    sy = 2 if tall else 1; gh = 7 * sy; y0 = (h - gh) // 2
    for i, c in enumerate(text):
        g = [r + [0, 0] for r in glyph(c)]
        for y in range(7 * sy):
            r = g[y // sy]
            for x in range(8):
                if r[x]:
                    for bx in ((0, 1) if bold and not r[x + 1] and not r[x + 2] else (0,)):
                        X = x0 + i * cw + x + bx
                        if 0 <= X < w: img[y0 + y][X] = fg
    for ry, row in enumerate(rows):
        for rx, t in enumerate(row):
            put_tile(bank, 0, t, [img[ry * 8 + y][rx * 8 + x] for y in range(8) for x in range(8)])
R = lambda a, n: list(range(a, a + n))
label(4, [R(0x8b, 4), R(0x9b, 4)], 'やめる', 1, 2)          # ゲーム: End (セレクトで ぬける)
label(4, [R(0xaa, 5), R(0xba, 5)], 'タイム', 1, 2)          # ゲーム: Time
label(2, [R(0x1c, 4), R(0x2c, 4)], 'やめる', 1, 2)          # 遊び方 9 ページ: End
label(2, [R(0x87, 5), R(0x97, 5)], 'タイム', 1, 2)          # 遊び方 13 ページ: Time
label(3, [R(0x80, 6), R(0x90, 6)], 'ワールド', 1, 0)        # 面えらび: World
label(3, [R(0xe3, 5)], 'あそびかた', 1, 0, tall=False, bold=False)   # 面えらび: SEL TUTORIAL

# ---------- 4. 面の おわりの 大きな 文字 (スプライト、CHR 4 の 表 1、8x4 タイル) ----------
def big(base, lines):
    """2 ばいの 大きさの 文字。美咲フォントの だく点は 1 ドットで つぶれるので、だく点は 大きく 描きなおす"""
    import unicodedata
    img = [[0] * 64 for _ in range(32)]
    def cells(c):                            # (ドットの 集まり, はば)
        n = unicodedata.normalize('NFD', c); dk = len(n) == 2 and n[1] == '\u3099'
        g = glyph(n[0] if dk else c); px = {(x * 2 + i, y * 2 + j) for y in range(7) for x in range(7) if g[y][x] for i in (0, 1) for j in (0, 1)}
        if dk: px |= {(x, y) for x in (15, 16, 18, 19) for y in range(4)}; return px, 20
        return px, 14
    y0 = (32 - 16 * len(lines)) // 2
    for j, s in enumerate(lines):
        cs = [cells(c) for c in s]; tw = sum(w for _, w in cs) + 2 * (len(cs) - 1); x = (64 - tw) // 2
        assert tw <= 62, s
        for px, w in cs:
            for X, Y in px: img[y0 + j * 16 + 1 + Y][x + X] = 1
            x += w + 2
    for y in range(32):                      # 白い ふち (元の GREAT と 同じ 色 3)
        for x in range(64):
            if img[y][x] == 0 and any(0 <= y + dy < 32 and 0 <= x + dx < 64 and img[y + dy][x + dx] == 1 for dy in (-1, 0, 1) for dx in (-1, 0, 1)):
                img[y][x] = 3
    for ty in range(4):
        for tx in range(8):
            put_tile(4, 1, base + ty * 16 + tx, [img[ty * 8 + y][tx * 8 + x] for y in range(8) for x in range(8)])
big(0x20, ['クリア！'])                       # GREAT
big(0x60, ['じかん', 'ぎれ！'])               # TIME UP

# ---------- 5. 題の 画面に 「にほんごばん (ひこうしき)」 ----------
JSR_TITLE = off(0x822e); assert d[JSR_TITLE:JSR_TITLE + 3] == bytes([0x20, 0xbf, 0x81])   # jsr DrawTitleText
blank1 = [t for t in range(1, 256) if not any(d[chr_at(1, 0, t):chr_at(1, 0, t) + 16])]
assert not any(d[chr_at(1, 0, 0):chr_at(1, 0, 0) + 16])
KANA1 = {}; clear = []
def t1(c):
    if c == ' ': return 0
    if c not in KANA1:
        t = blank1.pop(); KANA1[c] = t; clear.append(t); g = glyph(c)
        put_tile(1, 0, t, [3 if g[y][x] else 0 for y in range(8) for x in range(8)])    # 色 3 (こい 青)、地は 色 0 (白)
    return KANA1[c]
TITLE = [(26, 'にほんごばん (ひこうしき)')]
tbl = bytearray()
for s in TITLE:
    r, s = s; tiles = bytes(t1(c) for c in s); a = 0x2000 + r * 32 + (32 - len(s)) // 2
    tbl += bytes([a >> 8, a & 255, len(tiles)]) + tiles
for t in clear:                              # 題の 絵の その 場所は もとの 白に もどす (絵は 行 4〜19、列 8〜23)
    a = 0x2000 + (4 + t // 16) * 32 + 8 + t % 16; tbl += bytes([a >> 8, a & 255, 1, 0])
tbl += b'\0'
code_at = alloc(0); code = cpu(code_at); tbl_at = code + 48
asm = bytes([0x20, 0xbf, 0x81,               # jsr DrawTitleText
    0xad, 0x02, 0x20,                        # lda $2002
    0xa2, 0x00,                              # ldx #0
    0xbd, tbl_at & 255, tbl_at >> 8,         # L: lda tbl,x
    0xf0, 0x1b,                              # beq done
    0x8d, 0x06, 0x20, 0xe8,                  # sta $2006 / inx
    0xbd, tbl_at & 255, tbl_at >> 8, 0x8d, 0x06, 0x20, 0xe8,   # lda tbl,x / sta $2006 / inx
    0xbc, tbl_at & 255, tbl_at >> 8, 0xe8,   # ldy tbl,x / inx
    0xbd, tbl_at & 255, tbl_at >> 8,         # M: lda tbl,x
    0x8d, 0x07, 0x20, 0xe8, 0x88,            # sta $2007 / inx / dey
    0xd0, 0xf6,                              # bne M
    0xf0, 0xe0,                              # beq L (かならず とぶ)
    0x60])                                   # done: rts
# とび先の 確かめ: L = +8、M = +28、done = +40
assert asm[8] == 0xbd and asm[28] == 0xbd and asm[40] == 0x60 and 13 + asm[12] == 40 and 38 + asm[37] - 256 == 28 and 40 + asm[39] - 256 == 8
assert len(asm) <= 48 and len(tbl) < 256
b = alloc(48 + len(tbl)); d[b:b + len(asm)] = asm; d[b + 48:b + 48 + len(tbl)] = tbl
d[JSR_TITLE + 1] = code & 255; d[JSR_TITLE + 2] = code >> 8

open(OUT, 'wb').write(d)
print('遊び方の かな %d 字 (のこり %d タイル) / 題 %d 字 / PRG の 空き のこり %d バイト' % (len(KANA2), len(FREE2), len(KANA1), FREE[1] - FREE[0]))

# ---------- 確かめ用の 絵 (名前表を CHR で 描く) ----------
from PIL import Image
pal = (40, 200, 110, 255)
names = list(PAGES); im = Image.new('L', (4 * 260, ((len(names) + 3) // 4) * 244), 60)
for k, nm in enumerate(names):
    n = unrle_bytes(d[off(ptr(nm)[1]):])
    for i, t in enumerate(n[:960]):
        a = chr_at(2, 0, t)
        for y in range(8):
            for x in range(8):
                v = ((d[a + y] >> (7 - x)) & 1) | (((d[a + 8 + y] >> (7 - x)) & 1) << 1)
                im.putpixel(((k % 4) * 260 + (i % 32) * 8 + x, (k // 4) * 244 + (i // 32) * 8 + y), pal[v])
im.save('gg_check.png')
