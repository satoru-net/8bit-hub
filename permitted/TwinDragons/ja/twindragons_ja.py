# Twin Dragons (prototype、Antonio Montes / Garydos、zlib) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 twindragons_ja.py [out.nes]
#
# しくみ
#  - 題の 画面の 文字は 元は 「lda #文字 / sta $2007」を 1 字ずつ ならべた コード ($9238〜$948C、597 バイト)。
#    ここを 「表を 読んで 書く 小さな ループ + 文字の 表」に 書きかえ、のこりは jmp で とばす。
#  - 「LEVEL 1」は 同じ 形の コードなので、文字の 番号だけ かえて 「ステージ 1」に する
#  - かなの 字形 (美咲フォント 8x8) は、背景の パターン表 ($1000〜) の 空いて いる タイルに 置く。
#    ステージで 使う タイル (メタタイル・上の 帯) と 英字・数字は さわらない
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'twindragons.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'twindragons_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '21f199439f88369526b9f01268c0ec5a', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                      # NROM: PRG 32K、CHR 8K
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
BGT = C + 0x1000                              # 背景の パターン表

# ---------- かなの タイル ----------
# ステージで 使う タイル: メタタイルの 表 (00-17,1c-1f,24,68-6b,a0-a3,a6,a7,ab,c0-) と 上の 帯 (60-65)
USED = set(range(0x00, 0x18)) | set(range(0x1c, 0x20)) | {0x24} | set(range(0x60, 0x6c)) | {0xa0, 0xa1, 0xa2, 0xa3, 0xa6, 0xa7, 0xab}
FREE = [t for t in range(0x70, 0xc0) if t not in USED and not any(d[BGT + t * 16:BGT + t * 16 + 16])]
KANA = {}
def tile(c):
    if c == ' ': return 0x20
    if '0' <= c <= '9' or 'A' <= c <= 'Z' or c == '@': return ord(c)     # 元の 英字・数字
    if c not in KANA:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); KANA[c] = t; a = BGT + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)          # 元の 英字と 同じ 色 1
    return KANA[c]

# ---------- 1. 題の 画面 ----------
TITLE = [                     # (行, 文) は まん中に そろえる。(行, 文, 'r', 列) は その 列で おわる、(行, 文, 'l', 列) は その 列から
    (4, 'ツイン ドラゴンズ'),
    (5, 'TWIN DRAGONS'),
    (8, 'え', 'r', 14), (8, '@SURT', 'l', 16),        # なかまの 名前: 役目は 右 そろえ、名前は 左 そろえ (「@」は この ゲームの 字で ©)
    (9, 'こうかおん', 'r', 14), (9, '@SHIRU', 'l', 16),
    (10, 'おんがく・デザイン', 'r', 14), (10, '@GARYDOS', 'l', 16),
    (12, 'プログラムは ZLIB ライセンス'),
    (18, 'アルファばん'),
    (20, 'スタートを おしてね'),
    (25, 'にほんごばん (ひこうしき)'),
]
A0, A1 = 0x9238, 0x948d                       # もとの 文字を 書く コードの はじめと おわり
SET_ADDR = bytes([0x20, 0x63, 0x86])          # jsr $8663 (stx $2006 / sta $2006)
assert d[off(A0):off(A0) + 7] == bytes([0xa9, 0x8a, 0xa2, 0x20]) + SET_ADDR      # TWIN DRAGONS の 場所
assert d[off(A1) - 5:off(A1) + 3] == bytes([0xa9, 0x54, 0x8d, 0x07, 0x20, 0x20, 0xac, 0x9d])   # ...T のあと jsr init_sprites
tbl = bytearray()
for r, s, *al in TITLE:
    assert len(s) <= 32, s
    col = (32 - len(s)) // 2 if not al else al[1] - len(s) + 1 if al[0] == 'r' else al[1]
    a = 0x2000 + r * 32 + col
    tbl += bytes([a >> 8, a & 255, len(s)]) + bytes(tile(c) for c in s)
tbl += b'\0'
T = A0 + 37                                   # 表の 場所 (コードの すぐ あと)
code = bytes([
    0xa2, 0x00,                               # ldx #0
    0xbd, T & 255, T >> 8,                    # L (+2): lda tbl,x
    0xf0, 0x1b,                               # beq done
    0x8d, 0x06, 0x20, 0xe8,                   # sta $2006 / inx
    0xbd, T & 255, T >> 8, 0x8d, 0x06, 0x20, 0xe8,   # lda tbl,x / sta $2006 / inx
    0xbc, T & 255, T >> 8, 0xe8,              # ldy tbl,x / inx
    0xbd, T & 255, T >> 8,                    # M (+22): lda tbl,x
    0x8d, 0x07, 0x20, 0xe8, 0x88,             # sta $2007 / inx / dey
    0xd0, 0xf6,                               # bne M
    0xf0, 0xe0,                               # beq L (かならず とぶ)
    0x4c, A1 & 255, A1 >> 8,                  # done (+34): jmp もとの つづき
])
assert len(code) == 37 and 7 + code[6] == 34 and 32 + code[31] - 256 == 22 and 34 + code[33] - 256 == 2
assert all(code[i] == 0xbd or code[i] == 0xbc for i in (2, 11, 18, 22))
assert len(tbl) < 256 and len(code) + len(tbl) <= A1 - A0
blk = bytes(code) + tbl
d[off(A0):off(A1)] = blk + bytes([0xea]) * (A1 - A0 - len(blk))     # のこりは nop (とおらない)

# ---------- 2. LEVEL 1 → ステージ 1 ----------
LV = 0xa300                                   # lda #$cc / ldx #$21 / jsr set_addr / L E V E L ' '
want = bytes([0xa9, 0xcc, 0xa2, 0x21]) + SET_ADDR + b''.join(bytes([0xa9, ord(c), 0x8d, 0x07, 0x20]) for c in 'LEVEL ')
assert d[off(LV):off(LV) + len(want)] == want
for i, c in enumerate(' ステージ'):          # 7 文字目は ステージの 番号 (そのまま)
    d[off(LV) + 7 + i * 5 + 1] = tile(c)
assert d[off(LV) + 7 + 30:off(LV) + 7 + 36] == bytes([0xad, 0x42, 0x00, 0x18, 0x69, 0x31])

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / 題の 表 %d バイト (あき %d)' % (len(KANA), len(FREE), len(tbl), A1 - A0 - len(blk)))
