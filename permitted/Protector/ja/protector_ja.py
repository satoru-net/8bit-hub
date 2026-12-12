# Protector (Khopa、MIT) の 文字を 日本語に 差しかえる (非公式)。元の ROM だけを 読む。
# 作者からは メールで 翻訳の 許可を もらった。
# usage: python3 protector_ja.py [out.nes]
#
# しくみ
#  - お話の 9 行 (sentences) と「PRESS START」は ASCII の 文字列。put_str_ubuffer が 0x20 を 引いて タイルの 番号に する。
#    同じ 場所・同じ 長さで 書きかえる (文字 = タイルの 番号 + 0x20)
#  - 画面の 絵 (title・scenario・instructions・gameover) は neslib の RLE。ほどいて 文字を 置き、つめ直す。
#    元の 場所に 入らない ものは PRG の 空き ($FE90〜、0 で うまって いる) に 置き、読む 所 (lda #< / ldx #>) を 向けなおす
#  - 「SCORE:」は 4 か所 (map1・gameover の 絵と、書きかえの 表 2 つ)。同じ 長さで「スコア:」に
#  - かなの 字形 (美咲フォント 8x8) は パターン表 0 の 使って いない タイルに 置く。元の 字と 同じ 色 3 (面 0 と 面 1)
#  - ゲームの 動きは 変えない。RAM も 使わない
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
d = bytearray(open(os.path.join(HERE, '..', 'original', 'protector.nes'), 'rb').read())
assert hashlib.md5(d).hexdigest() == '12b27f817bdf937f79b662f14e048192', '元の ROM が ちがう'
OUT = sys.argv[1] if len(sys.argv) > 1 else 'protector_ja.nes'
P, C = 16, 16 + 0x4000                         # NROM-128: PRG 16K ($C000〜)、CHR 8K
off = lambda a: a - 0xc000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- かなの タイル (どの 画面でも スプライトでも 使って いない 番号) ----------
FREE = [0x88, 0x89, *range(0x8c, 0x90), 0x9e, 0x9f, 0xa0, 0xa1, 0xa2, 0xae, 0xaf, 0xb0, *range(0xb7, 0xc0), *range(0xc7, 0xd0),
        *range(0xd7, 0xdf), *range(0xe7, 0xf0), 0xf0, *range(0xf7, 0x100), 0x4f, 0x52, 0x55, 0x59, 0x5f, 0x6f, 0x78, 0x7f,
        0x02, *range(0x04, 0x08), 0x0a, 0x0b, *range(0x1b, 0x20), *range(0x3b, 0x40)]
ALL = set(FREE)
TILES = {}
def tile(c):
    if c == ' ': return 0
    if c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789:!/().': return ord(c) - 0x20
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0); a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])
    return TILES[c]
row = lambda s: [tile(c) for c in s]
def once(b):
    assert d.count(b) == 1, (b, d.count(b)); return d.index(b)

# ---------- 1. 文字列 (同じ 長さ) ----------
def string(old, new):
    a = once(old.encode() + b'\0'); assert len(new) <= len(old), new
    n = (len(old) - len(new)) // 2; t = row(' ' * n + new + ' ' * (len(old) - len(new) - n))
    b = bytes((v + 0x20) & 255 for v in t); assert 0 not in b
    d[a:a + len(b)] = b
for old, new in (
    ('   THESE ARE DARK TIMES   ', 'いまは くらい じだいだ。'),
    ('THE WORLD IS UNDER ATTACK ', 'せかいが おそわれて いる。'),
    ('AN INVISIBLE ENEMY IS HERE', 'めに みえない てきが きた。'),
    ('   THAT YOU ONLY CAN SEE  ', 'みえるのは きみ だけだ。'),
    ('       THE VIRUS...       ', 'その てきは ウイルス...'),
    ('    PROTECT THE NURSES    ', 'かんごしさんを まもって くれ。'),
    (' WITH YOUR ANTIVIRUS GUN  ', 'ウイルスを たおす じゅうで。'),
    ('  YOU ARE OUR ONLY HOPE   ', 'きみ だけが たよりだ。'),
    ('  GO AND ERADICATE THEM   ', 'さあ、やっつけに いこう!'),
    ('PRESS START', 'スタートで はじめる')): string(old, new)

# ---------- 2. SCORE: (絵と 書きかえの 表、4 か所) ----------
S = bytes([0x33, 0x23, 0x2f, 0x32, 0x25, 0x1a]); assert d[P:C].count(S) == 4
d[P:C] = d[P:C].replace(S, bytes(row('  スコア:')))

# ---------- 3. 画面の 絵 (neslib の RLE: [しるし] 字… [しるし][くり返す 数]、[しるし][0] で おわり) ----------
def unrle(a):
    tag = d[a]; o = []; i = a + 1
    while True:
        v = d[i]; i += 1
        if v != tag: o.append(v); continue
        n = d[i]; i += 1
        if n == 0: return o, i - a
        o += [o[-1]] * n
def rle(o):
    tag = next(v for v in range(1, 256) if v not in o); b = [tag]; i = 0
    while i < len(o):
        n = 1
        while i + n < len(o) and o[i + n] == o[i] and n < 255: n += 1
        b += [o[i], tag, n - 1] if n > 3 else [o[i]] * n
        i += n
    return bytes(b + [tag, 0])
def head(name):                                # 元の ソースの 表から ROM の 場所を さがす
    import re
    h = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2})', open(os.path.join(HERE, '..', 'original', name + '.h')).read()))
    return bytes(row('  スコア:')).join(h.split(S))
SCREENS = {
    'title': [(24, 9, 'にほんごばん (ひこうしき)', 13)],
    'scenario': [(23, 1, 'ドクター:', 7)],
    'instructions': [(1, 1, ' スタート', 5), (1, 7, 'いちじ ていし', 7), (4, 2, 'セレクト', 4), (4, 7, 'おんがく', 6), (4, 16, 'オン オフ', 5), (7, 7, 'おしながら うごくと むきは そのまま', 22), (10, 7, 'うつ', 4),
                     (13, 7, 'うごく', 4), (16, 7, 'きみ', 3), (19, 7, 'かんごしさん まもって あげよう', 19), (22, 7, 'ウイルス やっつけよう', 16), (27, 9, '  スタートで はじめる', 12)],
    'gameover': [(9, 11, ' ゲーム オーバー', 10)] }
pool = [[0xfe90, 0xffc0]]; assert not any(d[off(0xfe80):off(0xffc0)]); jobs = []
for name, ts in SCREENS.items():
    at = once(head(name)); o, n = unrle(at); assert len(o) == 1024
    a = at - P + 0xc000; pool.append([a, a + n])
    ref = [i for i in range(P, C - 4) if d[i] == 0xa9 and d[i + 1] == a & 255 and d[i + 2] == 0xa2 and d[i + 3] == a >> 8]; assert len(ref) == 1, (name, ref)
    assert not set(o[:960]) & ALL - {tile(c) for c in 'スコア'}, (name, '使って いる タイルを つぶす')
    for r, x, s, w in ts:
        t = row(s); w = max(w, len(t)); assert x + w <= 32
        o[r * 32 + x:r * 32 + x + w] = t + [0] * (w - len(t))
    b = rle(o); jobs.append((len(b), name, b, ref[0], n))
pool = [p for p in pool]
for p in pool[1:]: d[off(p[0]):off(p[1])] = bytes(p[1] - p[0])
for ln, name, b, ref, n in sorted(jobs, reverse=True):
    p = min((p for p in pool if p[1] - p[0] >= ln), key=lambda p: p[1] - p[0])
    a = p[0]; p[0] += ln; d[off(a):off(a) + ln] = b; d[ref + 1] = a & 255; d[ref + 3] = a >> 8
    print('%-13s %d → %d バイト $%04X' % (name, n, ln, a))
open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(FREE)), hashlib.md5(d).hexdigest())
