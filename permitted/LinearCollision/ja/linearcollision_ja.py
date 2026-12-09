# Linear Collision (Bryan McClain / ComprosoftCEO、GPL v3) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは メールで 翻訳の 許可を もらった。
# usage: python3 linearcollision_ja.py [out.nes]
#
# 同じ ROM は ja/source/ の ソース (元の ソースを 書きかえた もの、GPL v3) を NESASM 3.1 で 組んでも できる。
#
# しくみ
#  - 題の 画面は TitleData (Data/TitleData.asm) の 「回数, タイル」 の ならび (0 で おわり)。
#    ほどいて 文字を 書きかえ、同じ 形で ちぢめなおして バンク 0 の 空き ($9C00〜、$FF で うまって いる) に 置き、
#    ShowTitle の LDA #LOW(TitleData) / LDA #HIGH(TitleData) を 新しい 場所に 向ける (元の TitleData は そのまま 残る)
#  - かなの 字形 (美咲フォント 8x8) は パターン表 0 の 空いて いて 使わない タイル ($BB〜$CF、$6A〜$6F ...) に 置く。
#    作者の 言う とおり CHR には 空きが ある (後ろ 4K は ぜんぶ 空き、前 4K にも 32 まい)。
#    BG も スプライトも 前 4K を 使うので、前 4K の 空きを 使う。元の 字と 同じ 色 2 (面 1 だけ)
#  - 「PRESS START...」→「スタートで はじめる」、副題 「PHOTON IN A / GAUNTLET OF DOOM」→「ひかりの つぶ / きけんな めいろへ!」、
#    行 24 に 「にほんごばん (ひこうしき)」 (© の 行と 同じ 色の ならび)
#  - ロゴ (LINEAR COLLISION)・「© COMPROSOFT 2016」・COMPROSOFT:\> PRESENTS・LEVEL・TIME・READY は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'Main.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'linearcollision_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '38c7e1e370d2ec0dad835154e873c9d9', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (前 4K だけ 使う)
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (Main.fns と くらべて 確かめた もの) ----------
TITLE = 0x80ff                                 # TitleData
REF = 0xa3d8                                   # ShowTitle: LDA #LOW(TitleData) / STA Temp1 / LDA #HIGH(TitleData) / STA Temp2
NEW = 0x9c00                                   # バンク 0 の 空き ($8C1A〜$9FFF は $FF)
assert d[off(REF):off(REF) + 10] == bytes([0xa9, TITLE & 255, 0x8d, 0, 0, 0xa9, TITLE >> 8, 0x8d, 1, 0])
assert set(d[off(0x8c1a):off(0xa000)]) == {0xff}

# ---------- 字 ----------
ASCII = {chr(65 + i): 0x21 + i for i in range(26)}      # TextToHex の 表: A〜Z, 0〜9, . , ? ! : ; ' " @ # $ % ^ & | + - * = ` ~ _ / \ ( ) < > { } [ ]
ASCII.update({str(i): 0x3b + i for i in range(10)})
ASCII.update({c: 0x45 + i for i, c in enumerate('.,?!:;\'"@#$%^&|+-*=`~_/\\()<>{}[]')})
ASCII[' '] = 0x20
FREE = list(range(0xbb, 0xd0)) + list(range(0x6a, 0x70)) + [0x9f, 0xfb, 0xfc, 0x16, 0x17]   # 空いて いて どの 画面でも 使わない
for t in FREE: assert not any(d[C + t * 16:C + t * 16 + 16])
TILES = {}
def tile(c):
    if c in ASCII: return ASCII[c]
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0); a = C + t * 16
        d[a:a + 8] = bytes(8); d[a + 8:a + 16] = bytes(FONT[c])           # 色 2
    return TILES[c]

# ---------- TitleData を ほどく / ちぢめる ----------
def unpack(a):
    i = off(a); o = bytearray()
    while d[i]: o += bytes([d[i + 1]]) * d[i]; i += 2
    return o
def pack(n):
    o = bytearray(); i = 0
    while i < len(n):
        k = 1
        while i + k < len(n) and n[i + k] == n[i] and k < 255: k += 1
        o += bytes([k, n[i]]); i += k
    return bytes(o + b'\0')

nt = unpack(TITLE); assert len(nt) == 26 * 32          # 行 2〜27 ($2040〜)
def put(row, col, old, new, width=None):
    a = (row - 2) * 32 + col
    w = width or len(old)
    for i, c in enumerate(old.ljust(w)):
        assert nt[a + i] in ((0, 0x20) if c == ' ' else (tile(c),)), (row, old)
    pad = (w - len(new)) // 2                  # まわりは 0、文の 中の 空白は $20 (元と 同じ)
    nt[a:a + w] = bytes(pad) + bytes(tile(c) for c in new) + bytes(w - pad - len(new))
put(12, 8, '  PHOTON IN A', 'ひかりの つぶ', 16)       # 副題の わくの 中 (16 ます)、まん中に
put(13, 8, 'GAUNTLET OF DOOM', 'きけんな めいろへ!', 16)
put(20, 9, 'PRESS START...', 'スタートで はじめる', 14)
put(24, 9, '', 'にほんごばん (ひこうしき)', 14)
blob = pack(nt)
assert NEW + len(blob) <= 0xa000
d[off(NEW):off(NEW) + len(blob)] = blob
d[off(REF) + 1] = NEW & 255; d[off(REF) + 6] = NEW >> 8

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / 題の データ %d バイト (元 %d)' % (len(TILES), len(FREE), len(blob), 415))
