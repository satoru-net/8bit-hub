# Petris (Mark T. Tomczak、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 petris_ja.py [out.nes]
#
# しくみ
#  - 文字は 名前表に 「タイルを 1 つずつ ふやして」 書く (press_a_msg・pet_msg・win_text)。
#    「Pet!」 は タイル $EB〜$EE の 4 まい (長さは press_a_msg の 4) なので、同じ タイルに 「なでて!」を 描きなおす
#  - 「Press A!」「Player ? wins!」は やさしい 英語なので そのまま (サイトの きまり)。
#    ロゴ (Petris) と 「©2020 Mark T Tomczak」も そのまま
#  - 題の 画面: jsr load_copyright / jsr clear_copyright を PRG の 空き ($BF00〜、$FF で うまって いる) の
#    小さな 手続きに 向けて、もとの 手続きの あとに 行 24 へ 「にほんごばん (ひこうしき)」を 書く / 消す。
#    書くのは 画面を 止めて いる あいだ、消すのは もとと 同じ VBlank の 中 (14 回 ふえる だけで フレームは ふえない)。
#    RAM は 使わない (A・X だけ)
#  - かなの 字形 (美咲フォント 8x8) は、パターン表 0 の 空いて いて どの 画面でも 使わない タイル ($D0〜) に 置く。
#    元の 字と 同じ 色 1 (面 0 だけ)
#  - ファイルは 73744 バイト (ヘッダは PRG 16K・CHR 8K、うしろに 使わない CHR が つづく)。形は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'petris.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'petris_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'b754413869109ce548805e87297b90d1', '元の ROM が ちがう'
P, C = 16, 16 + 0x4000                        # NROM-128: PRG 16K ($8000〜、$C000 に ミラー)、CHR 8K (表 0 を 背景と スプライトの 両方で 使う)
off = lambda a: (a & 0x3fff) + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (nbasic の ソースと くらべて 確かめた もの) ----------
LOAD_COPY, CLEAR_COPY = 0x8612, 0x8646         # load_copyright / clear_copyright
PRESS_A, PET = 0x8bd1, 0x8bd5                  # press_a_msg / pet_msg の 表
FREE0, FREE1 = 0xbf00, 0xbffa                  # PRG の 空き
assert d[off(PRESS_A):off(PRESS_A) + 4] == bytes([0x21, 0xee, 0xe7, 4])
assert d[off(PET):off(PET) + 4] == bytes([0x21, 0xef, 0xeb, 3])
assert d[off(LOAD_COPY):off(LOAD_COPY) + 3] == bytes([0xa2, 0x00, 0xbd]) and d[off(CLEAR_COPY):off(CLEAR_COPY) + 3] == bytes([0xa2, 0x00, 0xbd])
assert set(d[off(FREE0):off(FREE1)]) == {0xff}

# ---------- かなの タイル ----------
FREE = list(range(0xd0, 0xe0))                 # 空いて いて どの 画面でも 使わない (元の ROM を 動かして 確かめた)
assert not any(d[C + 0xd0 * 16:C + 0xe0 * 16])
TILES = {}
def draw(t, c):
    a = C + t * 16; d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)     # 色 1
def tile(c):
    if c == ' ': return 0x00
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        TILES[c] = FREE.pop(0); draw(TILES[c], c)
    return TILES[c]

# ---------- 1. 「Pet!」 → 「なでて!」 (タイル $EB〜$EE、4 まい) ----------
assert not any(d[C + 0xed * 16:C + 0xef * 16])
for i, c in enumerate('なでて!'): draw(0xeb + i, c)

# ---------- 2. 題の 画面に 「にほんごばん (ひこうしき)」 ----------
S = 'にほんごばん (ひこうしき)'
ADDR = 0x2000 + 24 * 32 + (32 - len(S)) // 2   # 行 24 (©の 1 行 下)、まん中
tb = bytes(tile(c) for c in S)
def jsr(a): return bytes([0x20, a & 255, a >> 8])
def setaddr(): return bytes([0xa9, ADDR >> 8, 0x8d, 0x06, 0x20, 0xa9, ADDR & 255, 0x8d, 0x06, 0x20])
NEWLOAD = FREE0
code = jsr(LOAD_COPY) + setaddr() + bytes([0xa2, 0x00])                       # ldx #0
TBL_AT = None
loop = bytes([0xbd, 0, 0, 0x8d, 0x07, 0x20, 0xe8, 0xe0, len(S), 0xd0, 0xf5, 0x60])   # lda TBL,x / sta $2007 / inx / cpx #n / bne / rts
NEWCLEAR = NEWLOAD + len(code) + len(loop)
clear = jsr(CLEAR_COPY) + setaddr() + bytes([0xa9, 0x00, 0xa2, len(S), 0x8d, 0x07, 0x20, 0xca, 0xd0, 0xfa, 0x60])  # lda #0 / ldx #n / sta $2007 / dex / bne / rts
TBL_AT = NEWCLEAR + len(clear)
loop = bytearray(loop); loop[1] = TBL_AT & 255; loop[2] = TBL_AT >> 8
blob = code + bytes(loop) + clear + tb
for old, new in ((LOAD_COPY, NEWLOAD), (CLEAR_COPY, NEWCLEAR)):
    refs = [i for i in range(P, C) if d[i:i + 3] == jsr(old)]
    assert len(refs) == 1, hex(old)
    d[refs[0]:refs[0] + 3] = jsr(new)
assert FREE0 + len(blob) <= FREE1
d[off(FREE0):off(FREE0) + len(blob)] = blob

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), len(blob)))
