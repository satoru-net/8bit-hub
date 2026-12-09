# Fluffy Space Escape (IGW Games / Sarah Parker、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 fluffyspace_ja.py [out.nes]
#
# しくみ
#  - ROM は MMC1、PRG 16K×4 (0〜2 は $8000 に 切りかえ、3 は $C000 に 固定)、CHR 8K×2。
#    CHR 0 (ascii.chr) は 題・説明・クリア・ミス・おわりの 画面、CHR 1 (game.chr) は ゲーム中。
#    どちらも 前半 4K と 後半 4K が 同じ 中身で、bank_bg / bank_spr で ちかちか 切りかえるので、かなは 両方に 描く。
#  - 文は put_str(adr, str) で 書く (文字コード - 0x20 が タイル)。呼び出しは
#    jsr decsp4 / lda #<adr / ldy #2 / sta (sp),y / iny / lda #>adr / sta (sp),y /
#    lda #<str / ldy #0 / sta (sp),y / iny / lda #>str / sta (sp),y / jsr put_str  の 形。
#    新しい 文は バンク 0 の 空き ($9E20〜、0 で うまって いる) に 置き、lda #<str / #>str を そこに 向ける。
#    行の 位置 (adr) を 変える ものも ある。元の 文は そのまま 残る (使わなく なる だけ)。
#  - 箱の 中で 文の すぐ あとに 枠を 書く 画面 (クリア・ミス) は、文の 長さを 元と 同じに して 枠が ずれない ように する。
#  - 題の 画面: 名前表 (RLE) を ほどいて 行 25 に 「にほんごばん (ひこうしき)」を 足し、もう 一度 RLE に して
#    固定バンクの 空き ($E200〜) に 置く。vram_unrle に わたす lda #<title / ldx #>title を そこに 向ける。
#  - ゲーム中の 下の 欄: 「Speed:」→「はやさ:」、「Gems:」→「ほうせき:」(vram_put の lda # を かえる)。
#    かなは game.chr の、どの ステージ・スプライトでも 使わない 空きタイルに 描く。
#    ポーズの 「PAUSED / CONTINUE / RESET」は やさしい 英語なので そのまま。
#  - 「Fluffy Space Escape」(題名)、「A Ludum Dare 40 Game」、作った 日・ビルド番号の 行は そのまま。
#  - RAM・ゲームの 動きは 変えない。
import sys, os, json, hashlib, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'fluffyspace.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fluffyspace_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'f24fb1ba0e886741f4a73276bfed5d1a', '元の ROM が ちがう'
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
P = 16
B0 = P                       # バンク 0 ($8000〜)
FIX = P + 3 * 0x4000         # 固定バンク ($C000〜)
C0 = P + 0x10000             # CHR 0 (ascii.chr)
C1 = C0 + 0x2000             # CHR 1 (game.chr)
o0 = lambda a: B0 + a - 0x8000
of = lambda a: FIX + a - 0xc000

# ---------- 題の 名前表 (RLE) ----------
TITLE = 0xdf54; TLEN = 606
REF = 0x9235                                     # lda #<title / ldx #>title / jsr vram_unrle
assert d[o0(REF):o0(REF) + 7] == bytes([0xa9, 0x54, 0xa2, 0xdf, 0x20, 0x9a, 0xc3])
def unrle(b):
    tag = b[0]; out = []; p = 1; last = 0
    while True:
        x = b[p]; p += 1
        if x == tag:
            n = b[p]; p += 1
            if n == 0: return bytearray(out)
            out += [last] * n
        else: out.append(x); last = x
def rle(b, tag):
    out = [tag]; i = 0
    while i < len(b):
        x = b[i]; j = i
        while j < len(b) and b[j] == x and j - i < 256: j += 1
        n = j - i; out.append(x)
        if n == 2: out.append(x)
        elif n > 2: out += [tag, n - 1]
        i = j
    return bytes(out + [tag, 0])
TNAM = unrle(d[of(TITLE):of(TITLE) + TLEN]); assert len(TNAM) == 1024

# ---------- かなの タイル ----------
class Font:
    def __init__(s, base, free):
        s.base = base; s.map = {}; s.free = list(free)
        for t in s.free:
            for h in (0, 0x1000): assert not any(d[base + h + t * 16:base + h + t * 16 + 16]), hex(t)
    def tile(s, c):
        if c not in s.map:
            assert s.free, 'タイルが 足りない'
            t = s.free.pop(0); s.map[c] = t
            for h in (0, 0x1000):              # 前半と 後半の 両方 (色 1 = 面 0 だけ)
                a = s.base + h + t * 16; d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)
        return s.map[c]

# CHR 0: 空きタイルの うち、題の 名前表で 使う もの (星の すき間の 空白など) と 枠の 空白 (ff)・空白 (00) を のぞく。
# 題の スプライトは 8c〜bd の 絵の ある タイル
TF = Font(C0, [t for t in range(0x60, 0xff) if not any(d[C0 + t * 16:C0 + t * 16 + 16]) and t not in set(TNAM)])
# CHR 1: ステージの メタタイル・スプライトで 使わない 空きタイル (レベルの データと sprite.c から しらべた)
GF = Font(C1, [0x2a, 0x2b, 0x2e, 0x2f, 0x3a, 0x3b, 0x3e])

def enc(text):
    out = bytearray()
    for c in text:
        if c == '─': out.append((0xf2 + 0x20) & 255)           # 枠の 横線 (HUD_H)
        elif ord(c) < 0x80: out.append(ord(c))                # 元の 英字フォント
        else: out.append((TF.tile(c) + 0x20) & 255)
    assert 0 not in out
    return bytes(out)

# ---------- 1. put_str の 文 ----------
PAT = re.compile(rb'\xa9(.)\xa0\x02\x91\x5e\xc8\xa9(.)\x91\x5e\xa9(.)\xa0\x00\x91\x5e\xc8\xa9(.)\x91\x5e\x20\x0a\xce', re.S)
calls = []
for m in PAT.finditer(bytes(d[B0:B0 + 0x4000])):
    adr = m.group(1)[0] | m.group(2)[0] << 8; s = m.group(3)[0] | m.group(4)[0] << 8
    e = d.index(0, o0(s)); calls.append((m.start() + B0, adr, d[o0(s):e].decode()))
# (元の 文, 何番目の 呼び出しか) → (新しい 文, 列 (None は そのまま), 長さを 元と 同じに するか)
T = {
    # 説明 (箱の 中は 列 4〜26、文は 列 5 から)
    'The year is 2248.':      ('ときは 2248ねん。', None),
    'You are a rabbit, and':  ('あなたは うさぎ です。', None),
    'have been transported':  ('テレポーターの こしょうで', None),
    'into space after a':     ('うちゅうに とばされて', None),
    'teleporter mishap.':     ('しまいました。', None),
    'You must fight your':    ('うちゅうを すすんで', None),
    'way through space to':   ('いえに かえりましょう。', None),
    'make your way home.':    ('', None),
    'You can use gems to':    ('ほうせきを つかうと', None),
    'activate teleporters,':  ('テレポーターが うごきます。', None),
    'but beware; they are':   ('でも ほうせきは おもい!', None),
    'heavy! If you carry':    ('たくさん もつと', None),
    'too many, you will':     ('うごくのが とても', None),
    'slow down a lot!':       ('おそく なって しまいます!', None),
    'Good luck!':             ('がんばって!', 12),
    # ステージ クリア (文の あとに 空白と 枠が つづくので 長さは 15 の まま)
    'Level Complete!':        ('ステージ クリア!', 'same'),
    # ミス (12 と 10 の まま)
    "Bunny Didn't":           ('うさぎは ぶじに', 'same'),
    'Make it...':             ('かえれなかった...', 'same'),
    # おわり (箱は 列 4〜27)
    'Congratulations!':       ('おめでとう!', 13),
    'Our hero was able to':   ('きみの おかげで', None),
    'return home safely':     ('うさぎは ぶじに', None),
    'thanks to your':         ('いえに かえれました!', None),
    'quick thinking!':        ('', None),
    'Your quest is now':      ('これで ぼうけんは', None),
    'over.':                  ('おしまい です。', None),
    '- Stats -':              ('- きろく -', 11),
    'Deaths: NONE!':          ('ミス: なし!', None),
    'Deaths: ':               ('ミス: ', None),
    'Made in 48 hours':       ('Ludum Dare 40 の ために', None),
    'for Ludum Dare 40':      ('48じかんで つくりました', None),
    'Thanks for playing!':    ('あそんで くれて ありがとう!', None),
}
KEEP = {'Fluffy Space Escape', 'Built:  12/04/2017', '        01:52 UTC', 'Build:  33 (d98fe42)'}   # 題名と ビルドの 情報
FREE0, FREE1 = 0x9e20, 0xbff0
assert not any(d[o0(FREE0):o0(FREE1)])
pos = FREE0; done = set(); TABLE = []
for at, adr, s in calls:
    if s in KEEP: continue
    new, col = T[s]
    if col == 'same':
        k = len(s) - len(new); assert k >= 0, s
        new = ' ' * (k // 2) + new + ' ' * (k - k // 2)
    if isinstance(col, int):
        adr = (adr & ~31) | col
        d[at + 1] = adr & 255; d[at + 8] = adr >> 8
    if new: assert (adr & 31) + len(new) <= 27, (s, new)
    b = enc(new) + b'\0'
    d[o0(pos):o0(pos) + len(b)] = b
    d[at + 12] = pos & 255; d[at + 19] = pos >> 8
    pos += len(b); done.add(s); TABLE.append((s, new.strip()))
assert done == set(T), set(T) - done
assert pos <= FREE1

# ---------- 2. 題の 画面 ----------
nam = bytearray(TNAM)
JA = 'にほんごばん (ひこうしき)'
r, c = 25, (32 - len(JA)) // 2
assert not any(nam[r * 32:r * 32 + 32])
nam[r * 32 + c:r * 32 + c + len(JA)] = bytes((b - 0x20) & 255 for b in enc(JA))
nb = rle(nam, 1); assert unrle(nb) == nam
NEWT, FEND = 0xe200, 0xfff0
assert not any(d[of(0xe1d8):of(FEND)]) and NEWT + len(nb) <= FEND
d[of(NEWT):of(NEWT) + len(nb)] = nb
d[o0(REF) + 1] = NEWT & 255; d[o0(REF) + 3] = NEWT >> 8

# ---------- 3. ゲーム中の 下の 欄 ----------
def puts(tiles): return b''.join(bytes([0xa9, t, 0x20, 0x8d, 0xc5]) for t in tiles)
OLD_SPD = puts([0xe7, 0xe8, 0xe4, 0xe4, 0xe9, 0xea]); OLD_GEM = puts([0xe3, 0xe4, 0xe5, 0xe6, 0xea])
NEW_SPD = puts([0xff, 0xff] + [GF.tile(ch) for ch in 'はやさ'] + [0xea])      # 「  はやさ:」
NEW_GEM = puts([GF.tile(ch) for ch in 'ほうせき'] + [0xea])                   # 「ほうせき:」
for old, new in ((OLD_SPD, NEW_SPD), (OLD_GEM, NEW_GEM)):
    hits = [m.start() for m in re.finditer(re.escape(old), bytes(d[B0:B0 + 0x4000]))]
    assert len(hits) == 2, hits                 # 表 A と 表 B
    for h in hits: d[B0 + h:B0 + h + len(old)] = new
TABLE += [('Speed:', 'はやさ:'), ('Gems:', 'ほうせき:')]

open(OUT, 'wb').write(d)
print('かな CHR0 %d 字 (のこり %d) / CHR1 %d 字 / 文 %d バイト / 題 RLE %d バイト' % (len(TF.map), len(TF.free), len(GF.map), pos - FREE0, len(nb)))
if os.environ.get('TABLE'):
    for a, b in TABLE: print('| %s | %s |' % (a, b))
