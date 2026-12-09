# Codemaster (Daniel Vukelich、GPL v3) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは メールで 翻訳の 許可を もらった (2026-12-10)。
# usage: python3 codemaster_ja.py [out.nes]
#
# しくみ
#  - 画面は ぜんぶ ROM の 中の 名前表 (Game/src/Nametable/*.bin) を そのまま 写す だけ。
#    だから 名前表の 中の 文字の タイルを 書きかえる だけで よい。プログラムは 1 バイトも 変えない
#  - 題の 画面と むずかしさの 画面は パターン表 0、ほかは パターン表 1 を 背景に 使う。英字は 両方に 同じ ものが ある。
#    かなの 字形 (美咲フォント 8x8) も 両方の 表の 同じ 番号 ($C8〜) に 置く。そこは 両方とも 空いて いて、
#    どの 名前表にも スプライトにも 出て こない。元の 英字と 同じ ぬりかた (字 = 色 2、まわり = 色 3)
#  - コマの 絵 ($80〜$AF) は プログラムが 名前表に 書くが、かなの タイルとは かさならない
#  - 「1PLAYER / 2PLAYER」「GAME OVER」「PRESS START」「A+↑」などは やさしい 英語 なので そのまま。
#    ロゴ・「BY DANIEL VUKELICH」・「©2013」も そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'Game', 'ROM', 'CodeMaster_Main.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'codemaster_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'd13ce58d2b18b1fe2040658a80a9d436', '元の ROM が ちがう'
P, C = 16, 16 + 0x4000                         # NROM-128: PRG 16K ($C000〜)、CHR 8K
off = lambda a: a - 0xc000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 名前表の 場所 (ソースの titlescreen など) ----------
TITLE, TWOP, OVER, DIFF = 0xcb19, 0xcf19, 0xd719, 0xdb19

# ---------- 英字 (元の フォント) ----------
EN = {' ': 0x00, ':': 0x23, '1': 0x1b, '2': 0x1c}
for i, c in enumerate('ABCDEGHIKLNO'): EN[c] = 0x24 + i
for i, c in enumerate('PRSTUVWY'): EN[c] = 0x30 + i
EN['M'], EN['F'] = 0x3e, 0x3f

# ---------- かなの タイル ----------
FREE = list(range(0xc8, 0xd0)) + list(range(0xd8, 0xe0)) + list(range(0xe8, 0xf0)) + list(range(0xf4, 0x100))
for t in FREE: assert not any(d[C + t * 16:C + t * 16 + 16]) and not any(d[C + 0x1000 + t * 16:C + 0x1000 + t * 16 + 16])
TILES = {}
def tile(c):
    if c in EN: return EN[c]
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0)
        for a in (C + t * 16, C + 0x1000 + t * 16):                              # 表 0 と 表 1
            d[a:a + 8] = bytes(255 - b for b in FONT[c]); d[a + 8:a + 16] = b'\xff' * 8   # 字 = 色 2、まわり = 色 3
    return TILES[c]

def put(nt, row, col, old, new, width=None):
    """名前表 nt の 行 row・列 col に ある 英語 old を new に する (のこりは 空白)"""
    width = width or len(old)
    a = off(nt) + row * 32 + col
    assert d[a:a + len(old)] == bytes(EN[c] for c in old), (old, d[a:a + len(old)].hex())
    assert len(new) <= width, new
    d[a:a + width] = bytes(tile(c) for c in new.ljust(width))

def put_blank(nt, row, col, new):
    a = off(nt) + row * 32 + col
    assert not any(d[a:a + len(new)]), '空いて いない'
    d[a:a + len(new)] = bytes(tile(c) for c in new)

# 1. 題の 画面: 行 26 (©2013 の 2 行 上、左の 空き) に 「にほんごばん (ひこうしき)」
put_blank(TITLE, 26, 1, 'にほんごばん (ひこうしき)')
# 2. むずかしさ を えらぶ 画面
put(DIFF, 9, 13, 'SELECT', 'むずかしさを')
put(DIFF, 10, 11, 'DIFFICULTY', '   えらんで')
put(DIFF, 14, 13, 'NORMAL', 'ふつう')
put(DIFF, 16, 13, 'HARD', 'むずかしい', 5)
# 3. 2P が あんごうを きめる 画面
put(TWOP, 6, 8, 'PLAYER 2:SET CODE', ' 2P が あんごうを きめる')
# 4. GAME OVER の 画面
put(OVER, 10, 10, 'THE CODE WAS', '   あんごう は')

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(FREE)))
