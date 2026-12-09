# Vaadivasal / வாடிவாசல் (Dinesh Richard、MIT) の タミル語の 文字を 日本語に 差しかえる (非公式の 日本語訳)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 vaadivasal_ja.py [out.nes]
#
# しくみ
#  - 画面 (題・アリーナ・まけ・かち) の 名前表は ROM に そのまま (1024 バイト、ちぢめて いない) 入って いるので、
#    タミル語の 文字の 場所に かなの タイルを 書く
#  - かなの 字形 (美咲フォント 8x8) は、背景の パターン表 ($1000〜) の、タミル語の 文字が あった タイルと
#    どの 画面でも 使って いない タイルに 置く。「まけ」「かち!」は 2 ばいの 大きさで 描く
#  - 作者の ロゴ (வாடிவாசல்) と 牛の 絵は そのまま。題の 画面の 下に 「にほんごばん (ひこうしき)」を 書く
#  - 「スタートを おしてね」の 点めつは 元の コードが 題の 名前表の 行 23〜25 (列 8〜23) を 写して いる。
#    3 つの 画面で 同じ 文に して あるので、そのまま 使える
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'vaadivasal.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'vaadivasal_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '1f1a6920a3e8484b2546fc18c7f6eaec', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                        # NROM: PRG 32K、CHR 8K (0〜: スプライト、$1000〜: 背景)
off = lambda a: a - 0x8000 + P
BGT = C + 0x1000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
MAPS = {'arena': 0x93a3, 'title': 0x97b3, 'gameover': 0x9bb3, 'win': 0x9fb3}   # 名前表の 番地 (src/main.s の .incbin)
nam = {k: bytearray(d[off(a):off(a) + 1024]) for k, a in MAPS.items()}
BLACK = 0x0f                                   # 黒い タイル (TILE_EMPTY)

# ---------- 使える タイル ----------
TAMIL = set(range(0xc0, 0xc6)) | set(range(0xd0, 0xd6)) | set(range(0x08, 0x0c)) | set(range(0x18, 0x20)) \
      | set(range(0xe0, 0xe7)) | set(range(0xf0, 0xf7)) | {0xc6, 0xc7, 0xe7, 0xe8, 0xe9, 0xd6, 0xd7, 0xf7, 0xf8, 0xf9, 0xde}
used = set()
for n in nam.values(): used |= set(n[:960])
used |= {BLACK, 0x28, 0x29, 0x2a, 0x2b, 0x2c, 0x2d, 0x2e, 0x2f, 0x38, 0x39}   # 点数の 数字 (ScoreTileTable)
FREE = sorted(TAMIL) + [t for t in range(256) if t not in used and t not in TAMIL]
for n in nam.values():                         # タミル語の 文字を 消す (黒に する)
    for i in range(960):
        if n[i] in TAMIL: n[i] = BLACK

def put(t, rows, fg):                          # rows: 8 行の ビット、fg: 色 (1〜3)、地は 色 0 (黒)
    a = BGT + t * 16
    for y in range(8):
        d[a + y] = rows[y] if fg & 1 else 0; d[a + 8 + y] = rows[y] if fg & 2 else 0
TILES = {}
def tile(c, fg):
    if c == ' ': return BLACK
    if (c, fg) not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[(c, fg)] = t; put(t, FONT[c], fg)
    return TILES[(c, fg)]
def text(name, r, c0, s, fg):
    for i, c in enumerate(s):
        nam[name][r * 32 + c0 + i] = tile(c, fg)
def center(name, r, c0, c1, s, fg):            # 列 c0〜c1 の まん中に
    text(name, r, c0 + (c1 - c0 + 1 - len(s)) // 2, s, fg)

def big(name, r, c0, c1, s, fg):               # 2 ばいの 字 (1 字 2x2 タイル、「!」は 1x2)
    w = sum(1 if c == '!' else 2 for c in s)
    c = c0 + (c1 - c0 + 1 - w) // 2
    for ch in s:
        g = FONT[ch]
        img = []
        for y in range(16):                    # たて よこ 2 ばい
            v = g[y // 2]; o = 0
            for x in range(8):
                if v & (0x80 >> x): o |= 3 << (14 - 2 * x)
            img.append(o)
        if ch == '!':                          # 「!」は まん中の 8 ドットだけ (はば 1 タイル)
            for k in range(2):
                t = FREE.pop(0); put(t, [(img[k * 8 + y] >> 6) & 255 for y in range(8)], fg); nam[name][(r + k) * 32 + c] = t
            c += 1; continue
        for k in range(2):
            for j in range(2):
                t = FREE.pop(0); put(t, [(img[k * 8 + y] >> (8 * (1 - j))) & 255 for y in range(8)], fg)
                nam[name][(r + k) * 32 + c + j] = t
        c += 2

# ---------- 1. 文字 ----------
# 「START'ஐ அழுத்தவும்」 (スタートを おして) : 題・まけ・かち の 行 24 (黒い わくは 列 8〜23)
for k in ('title', 'gameover', 'win'):
    center(k, 24, 9, 22, 'スタートを おしてね', 2)
# アリーナの 下の 帯: 「உயிர்」 (いのち)、「பிடிபட்ட காளை」 (つかまえた うし) と 点数
text('arena', 27, 1, 'いのち', 3)
text('arena', 27, 20, 'つかまえた うし', 3)
# まけ・かち の 画面: 「பிடிபட்ட காளை 00」
for k in ('gameover', 'win'):
    text(k, 18, 11, 'つかまえた うし', 3)
# 大きな 字: 「தோல்வி」 (まけ)、「வெற்றி」 (かち)
big('gameover', 15, 11, 21, 'まけ', 1)
big('win', 15, 11, 21, 'かち!', 1)
# ロゴの すぐ 下に 読み方 (行 9、ロゴの 黒い わくに つなげる)
for k in ('title', 'gameover', 'win'):
    for c in range(10, 22): nam[k][9 * 32 + c] = BLACK
    center(k, 9, 10, 21, 'ヴァーディヴァーサル', 2)
    assert all(v == 0xff for v in nam[k][960 + 2 * 8 + 2:960 + 2 * 8 + 6])                # 行 8〜11 の 色の 組
# 題の 画面の 下に 黒い わくを 足して 「にほんごばん (ひこうしき)」 (行 26〜28、列 8〜23。色の 組は 行 23〜25 と 同じ 3)
for r in (26, 27, 28):
    for c in range(8, 24): nam['title'][r * 32 + c] = BLACK
center('title', 27, 9, 22, 'にほんごばん (ひこうしき)', 2)
assert all(v == 0xff for v in nam['title'][960 + 6 * 8 + 2:960 + 6 * 8 + 6])           # 行 24〜27 の 色の 組
assert all(v & 0x0f == 0x0f for v in nam['title'][960 + 7 * 8 + 2:960 + 7 * 8 + 6])      # 行 28〜29

for k, a in MAPS.items(): d[off(a):off(a) + 1024] = nam[k]
open(OUT, 'wb').write(d)
print('かな %d 字 / あいて いる タイル のこり %d' % (len(TILES), len(FREE)))
