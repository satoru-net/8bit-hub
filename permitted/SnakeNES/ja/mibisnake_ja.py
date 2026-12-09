# Snake NES (Mibi88、BSD 3 条項) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは メールで 翻訳の 許可を もらった (BSD の 決まりを 守れば 自由)。
# usage: python3 mibisnake_ja.py [out.nes]
#
# しくみ
#  - 文は 0 で おわる ASCII の 文字列。NMI が nambuffer を 名前表に 書く
#  - 「Press START」(12 バイト) の 場所に 「スタートで はじめる」(11 バイト) を 書き、
#    LOAD_PRESS_START の 書き始めの 列 (lda #$0A) を 1 つ 右に して まん中に そろえる
#  - 題の 画面: 「v.1.1」の 文字列を PRG の 空き ($8500〜、0 で うまって いる) に うつし、うしろに 空白 ($20) と
#    「にほんごばん (ひこうしき)」を つなげる。LOAD_VERSION の lda VERSION,x (2 か所) を 新しい 場所に 向ける。
#    元と 同じ 1 回の 書きこみ (同じ フレーム) で 行 22 に 出るので、フレームの 数も RAM も 元と 同じ
#  - かなの 字形 (美咲フォント 8x8) は パターン表 0 の 空いて いて 使わない タイル ($83〜) に 置く。
#    元の 字と 同じ 色 3 (面 0 と 面 1)
#  - 「SNAKE」「Score:」「GAME OVER」は そのまま (やさしい 英語)。「(c) Mibi88」「v.1.1」も そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'snake.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'mibisnake_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '60aa5cd8b2e89114ff8b40e53e47e8fe', '元の ROM が ちがう'
P, C = 16, 16 + 0x4000                        # NROM-128: PRG 16K ($8000〜 で 組んで ある、$C000 に ミラー)、CHR 8K
off = lambda a: (a & 0x3fff) + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (snake.s と くらべて 確かめた もの) ----------
PRESS, VERSION = 0x84a2, 0x84cb                # PRESS_START / VERSION の 文字列
PRESS_COL = 0x827c                             # LOAD_PRESS_START: lda #$21 / sta namptr / lda #$0A ← ここ
VER_REFS = (0x8261, 0x826d)                    # LOAD_VERSION: lda VERSION,x
FREE0, FREE1 = 0x8500, 0xbffa
assert bytes(d[off(PRESS):off(PRESS) + 12]) == b'Press START\0'
assert bytes(d[off(VERSION):off(VERSION) + 6]) == b'v.1.1\0'
assert d[off(PRESS_COL) - 5:off(PRESS_COL) + 1] == bytes([0xa9, 0x21, 0x85, 0x12, 0xa9, 0x0a])
for r in VER_REFS: assert d[off(r):off(r) + 3] == bytes([0xbd, VERSION & 255, VERSION >> 8])
assert not any(d[off(0x84d0):off(FREE1)])

# ---------- かなの タイル ----------
FREE = list(range(0x83, 0x100))                # 空いて いて どの 画面でも 使わない
assert not any(d[C + 0x83 * 16:C + 0x100 * 16])
TILES = {}
def tile(c):
    if c.isascii(): return ord(c)                # 元の 字 (ASCII と 同じ 番号)
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0); a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])      # 色 3
    return TILES[c]
def text(s): return bytes(tile(c) for c in s) + b'\0'

# ---------- 1. 「Press START」 → 「スタートで はじめる」 ----------
t = text('スタートで はじめる'); assert len(t) <= 12
d[off(PRESS):off(PRESS) + len(t)] = t
d[off(PRESS_COL)] = 0x0b                       # 列 10 → 11 (10 文字を まん中に)

# ---------- 2. 題の 画面に 「にほんごばん (ひこうしき)」 ----------
S = 'にほんごばん (ひこうしき)'
START = 0x2297                                 # 「v.1.1」を 書く 場所 (行 20、列 23)
TO = 0x2000 + 22 * 32 + (32 - len(S)) // 2     # 行 22、まん中
v = text('v.1.1' + ' ' * (TO - START - 5) + S)
assert FREE0 + len(v) <= FREE1 and len(v) < 0x100
d[off(FREE0):off(FREE0) + len(v)] = v
for r in VER_REFS: d[off(r) + 1] = FREE0 & 255; d[off(r) + 2] = FREE0 >> 8

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), len(v)))
