# JezNES (Taylor Woll、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 jeznes_ja.py [out.nes]
#
# しくみ
#  - 元の ROM は 作者の v0.4.0-alpha の リリース (GitHub の Releases の jeznes.nes、original/ の ソースも その タグ)
#  - 画面 (題・あそぶ 画面・レベル クリア・ゲーム オーバー) は neslib の RLE で ちぢめた 名前表 (src/screens/*.h)。
#    ほどいて 文字を 書きかえ、同じ RLE で ちぢめなおして PRG の 空き ($E000〜、0 で うまって いる) に 置き、
#    vram_unrle を よぶ 前の lda #< / ldx #> を 新しい 場所に 向ける
#  - かなの 字形 (美咲フォント 8x8) は、背景の パターン表 ($1000〜) の 空いて いて 使わない タイル ($C0〜$FF) に 置く。
#    元の 字と 同じ 色 1 (面 0 だけ)
#  - 数字を 書く 場所 (HUD・点数) は 元と 同じ なので、プログラムは 変えない。RAM も 使わない
#  - かんたんな 英語 (1 PLAYER・2 PLAYERS・LEVEL・SCORE・GAME OVER・PAUSE!) は そのまま。
#    ロゴ (JEZ NES) と 「© 2023 BOINGOING」も そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'jeznes.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'jeznes_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '5d6baca880b0b8067bbf2973c5af909b', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (0〜: スプライト、$1000〜: 背景)
BG = C + 0x1000
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の 字の タイル ----------
ASCII = {chr(65 + i): 4 + i for i in range(26)}
ASCII.update({str(i): 0x1e + i for i in range(10)})
ASCII.update({'!': 0x28, '%': 0x36, '(': 0x39, ')': 0x3a})

# ---------- かなの タイル ----------
FREE = list(range(0xc0, 0x100))                # 空いて いて どの 画面でも 使わない
assert not any(d[BG + 0xc0 * 16:BG + 0x100 * 16])
TILES = {}
def tile(c, blank):
    if c == ' ': return blank
    if c in ASCII: return ASCII[c]
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0); a = BG + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)              # 色 1
    return TILES[c]

# ---------- neslib の RLE ----------
def unrle(a):
    i = off(a); tag = d[i]; i += 1; o = bytearray(); last = 0
    while True:
        b = d[i]; i += 1
        if b != tag: o.append(b); last = b; continue
        n = d[i]; i += 1
        if n == 0: return o
        o += bytes([last]) * n
def rle(n, tag=1):
    assert tag not in n
    o = bytearray([tag]); i = 0
    while i < len(n):
        k = 1
        while i + k < len(n) and n[i + k] == n[i] and k < 255: k += 1
        o.append(n[i])
        if k == 2: o.append(n[i])                                           # 2 こ だけは そのまま
        elif k > 2: o += bytes([tag, k - 1])
        i += k
    return bytes(o + bytes([tag, 0]))

# 画面: (元の 場所、lda #< / ldx #> の 場所、すきまの タイル、[(行, 列, 元の 文, 新しい 文)])
SCREENS = [
    (0xc673, 0x9292, 0x70, [                   # 題
        (25, 9, '', 'にほんごばん (ひこうしき)'),
    ]),
    (0xc53a, 0x944b, 0x60, [                   # あそぶ 画面の HUD
        (24, 12, 'CLEAR%', 'けした%'),
        (25, 3, 'LIVES', 'のこり'),
        (25, 12, 'TARGET', 'もくひょう'),
    ]),
    (0xc3aa, 0xa92a, 0x70, [                   # レベル クリア
        (5, 14, 'COMPLETE!', 'クリア!'),
        (7, 5, 'LIFE BONUS', 'のこり ボーナス'),
        (9, 5, 'CLEAR BONUS', 'けした ボーナス'),
        (24, 16, 'CONTINUE', 'つづける'),
    ]),
    (0xc27a, 0x94a2, 0x70, [                   # ゲーム オーバー
        (24, 16, 'RETRY', 'もういちど'),
        (26, 16, 'QUIT', 'やめる'),
    ]),
]
FREE0, FREE1 = 0xe000, 0xf000                  # PRG の 空き (DATA は 0 バイト、SAMPLES は 使って いない)
assert not any(d[off(0xc7d7):off(0xfffa)])
at = FREE0
for src, ref, blank, edits in SCREENS:
    nt = unrle(src); assert len(nt) == 1024
    for r, x, old, new in edits:
        a = r * 32 + x
        assert bytes(nt[a:a + len(old)]) == bytes(tile(c, blank) for c in old), (r, old)
        assert len(new) <= len(old) or not old
        if not old: assert set(nt[a:a + len(new)]) == {blank}
        nt[a:a + max(len(old), len(new))] = bytes(tile(c, blank) for c in new.ljust(len(old)))
    blob = rle(nt)
    i = off(ref)
    assert d[i:i + 4] == bytes([0xa9, src & 255, 0xa2, src >> 8])
    d[i + 1] = at & 255; d[i + 3] = at >> 8
    d[off(at):off(at) + len(blob)] = blob
    at += len(blob)
assert at <= FREE1

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), at - FREE0))
