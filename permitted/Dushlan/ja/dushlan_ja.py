# Dúshlán (Peter McQuillan、BSD 3 条項) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 dushlan_ja.py [out.nes]
#
# しくみ
#  - 文は data.inc の 「文字の ならび, 0, x, y」 ($F440〜$F6E2)。同じ 場所に かなの タイル番号を 書く
#    (どれも 元より 短いので ずれない)。x は まん中に なる ように かえる ことが ある。
#    レベルの 名前は 1 つ 20 バイト (17 字 + 0, x, y) の 表なので、17 字に そろえる
#  - メニューの 「(ふつう)」などは 切りかえると 同じ 場所に 書くので、同じ なかまの 中で 同じ 長さに そろえる
#  - SAVED・SCORE・GHOST・LINES・BOMBS・Off は 絵の タイル (6 まい / Off は 4 まい) なので、
#    同じ タイルに かなを まん中 そろえで 描きなおす。HIGH・NEXT は 背景の 名前表 (RLE) の 字を 書きかえる
#  - YOU WIN の ブロックの 大きな 字は、ブロックで 描いた かな (7 行) 「ゲーム クリア!」に する。GAME OVER は 英語の まま。
#    画面を 消した すぐ あと (画面を 止めて いる 間) に 直接 書き、元の ロゴを 書いて いた 所では 同じ 10 フレーム 待つ
#    (フレームの 数は 元と 同じ)。「ゲーム」の 行は 2 つで 同じ データを 使う
#  - 題の 画面: TitleScreen の jsr ClearScreen を 小さな 手続きに 向けて、画面を 消した すぐ あとに
#    「にほんごばん (ひこうしき)」を 書く (フレームは ふえない)
#  - かなの 字形 (美咲フォント 8x8) は、パターン表 0 (背景と スプライト) の 空いて いる タイルに 置く
#  - ロゴ (DÚSHLÁN)、「(c)2016 Peter McQuillan」、Teuthida の イカの 絵 (Music by Teuthida) は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'dushlan.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'dushlan_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '562731c16429c8948fe4b40072db1903', '元の ROM が ちがう'
O = bytes(d)                                   # 元の まま (確かめ用)
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (表 0: 字・ブロック、表 1: イカの 絵)
off = lambda a: a - 0x8000 + P
cpu = lambda i: i - P + 0x8000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
BLANK = 8                                      # BLANKSPACE (からの タイル)

# ---------- 元の ROM の 場所 (asm6 の ソースと くらべて 確かめた もの) ----------
WAITFRAME, CLEARSCREEN, TURNON, TURNOFF = 0x98a7, 0x9862, 0x9888, 0x989e
PWWB, LOGOADDR = 0x9a67, 0xd1                  # PrintWordsWithBlocks、logoaddr (ゼロページ 2 バイト)
STR0, STR1 = 0xf440, 0xf6e3                    # 文の データ (level_str 〜 levelnames)
BGRLE = 0xf70d                                 # graphics.rle (ゲームの 画面)
GAMEOVER, YOUWIN, LOGOEND = 0xfc45, 0xfcf8, 0xfd83
FREE0, FREE1 = 0xfe37, 0xfffa                  # PRG の さいごの 空き (0 で うまって いる)
assert d[off(CLEARSCREEN):off(CLEARSCREEN) + 3] == bytes([0x20, TURNOFF & 255, TURNOFF >> 8])
assert d[off(TURNON):off(TURNON) + 3] == bytes([0x2c, 0x02, 0x20])          # bit $2002
assert d[off(TURNOFF):off(TURNOFF) + 3] == bytes([0xa9, 0x00, 0x8d])
assert d[off(GAMEOVER):off(GAMEOVER) + 4] == bytes([8, 3, 8, 14]) and d[off(YOUWIN):off(YOUWIN) + 4] == bytes([10, 3, 8, 14])
assert d[off(LOGOEND) - 1] == 255 and not any(d[off(FREE0):off(FREE1)])

# ---------- かなの タイル (表 0) ----------
def unrle(a):
    i = off(a); tag = d[i]; i += 1; o = bytearray(); last = 0
    while True:
        b = d[i]; i += 1
        if b != tag: o.append(b); last = b; continue
        n = d[i]; i += 1
        if n == 0: assert len(o) == 1024; return o
        o += bytes([last]) * n
empty = lambda t: not any(d[C + t * 16:C + t * 16 + 16])
USED = set(unrle(BGRLE)[:960]) | {BLANK, 0x20}
FREE = [t for t in range(0x80, 0x100) if empty(t) and t not in USED]
TILES = {}
def tile(c):
    if isinstance(c, int): return c
    if c == ' ': return 0x20
    if ord(c) < 0x7f and not empty(ord(c)): return ord(c)          # 元の 英字・数字・記号 (タイル = ASCII)
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[c] = t; a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)          # 元の 字と 同じ 色 1
    return TILES[c]
tiles = lambda s: bytes(tile(c) for c in s)

# ---------- 1. 文 ----------
def restr(old, new, x=None, pad=0):
    ob = old.encode('latin-1')
    i = d.find(ob + b'\0', off(STR0), off(STR1)); assert i > 0 and d.find(ob + b'\0', i + 1, off(STR1)) < 0, old
    ox, oy = d[i + len(ob) + 1], d[i + len(ob) + 2]
    nb = tiles(new.ljust(pad)); assert len(nb) <= len(ob), (old, new)
    d[i:i + len(nb) + 3] = nb + bytes([0, ox if x is None else x, oy])
ctr = lambda s: (32 - len(s)) // 2
restr('LEVEL ', 'レベル', x=14)                                  # 番号は 列 18 に 書かれる
restr('LEFT', 'のこり')
restr('NEW HIGH SCORE', 'あたらしい ハイスコア', x=ctr('あたらしい ハイスコア'))
restr('CONGRATULATIONS', 'おめでとう!', x=ctr('おめでとう!'))
restr('PAUSED', 'ポーズ', x=14)                                  # 消す ときは 列 13〜18 の 空白 6 字
J = [('DEFUSE ALL THE BOMBS', 'じかんが なくなる まえに'), ('BEFORE TIME RUNS OUT', 'ばくだんを ぜんぶ とめよう'),
     ('REACH YOUR TARGET LINES', 'ブロックが なくなる まえに'), ('BEFORE YOUR PIECES RUN OUT', 'きめられた かずの ラインを けそう')]
for o, n in J: restr(o, n, x=ctr(n))
restr('Music and sounds by Teuthida', 'おんがく・こうかおん: Teuthida', x=ctr('おんがく・こうかおん: Teuthida'))
for o, n in [('Start Game', 'ゲーム スタート'), ('Difficulty', 'むずかしさ'), ('Drop Method', 'おとしかた'),
             ('In Game Music', 'ゲームの おんがく'), ('Controls', 'そうさ')]:
    restr(o, n)                                                   # 列 5 (左の 矢じるしで えらぶ)
GROUPS = [[('(Normal) ', '(ふつう)'), ('(Hard)   ', '(むずかしい)')],
          [('(Full)      ', '(いっきに)'), ('(While Held)', '(おしている あいだ)'), ('(Mixture)   ', '(りょうほう)')],
          [('(Theme A)', '(きょく A)'), ('(Theme B)', '(きょく B)'), ('(Theme C)', '(きょく C)'), ('(Off)    ', '(なし)')],
          [('(Down=Drop)', '(した=おとす)'), ('(Down=Spin)', '(した=まわす)')]]
for g in GROUPS:                                                  # 列 19 から。同じ なかまは 同じ 長さに
    w = max(len(n) for _, n in g)
    for o, n in g: restr(o, n, pad=w)
# ゴーストの 「On」 (左右は 空白の タイル 8)。「Off」は 絵の タイル (下の 2.)
i = d.find(bytes([8]) + b'On' + bytes([8, 0, 3, 21]), off(STR0), off(STR1)); assert i > 0
d[i + 1:i + 3] = tiles('オン')
# レベルの 名前: 17 字 + 0, 7, 26 が 10 こ
LV = d.find(b'1 - Nice and Easy\0\x07\x1a', off(STR0), off(STR1)); assert LV > 0
NAMES = ['のんびり いこう', 'スパイスを ちょっと', 'さかさまの せかい', 'ながれぼし', 'もっと ながれぼし',
         'チクタク', 'カウントダウン', 'すべる ゆか', 'ごちゃまぜ', 'のぼる ゆか']
OLDN = ['Nice and Easy', 'Spice it up', "G'day Mate", 'Shooting Star', 'More Stars', 'Tick Tock', 'Countdown',
        'Sliding Floor', 'Mix it up', 'Rising Fall']
for k, s in enumerate(NAMES):
    e = LV + 20 * k; assert OLDN[k].encode() in d[e:e + 17] and d[e + 17:e + 20] == bytes([0, 7, 26])
    s = '%d - %s' % (k + 1, s); assert len(s) <= 17; s = ' ' * ((17 - len(s)) // 2) + s
    d[e:e + 17] = tiles(s.ljust(17))

# ---------- 2. ゲームの 画面の 見出し ----------
def label(t0, n, s):                           # タイル t0〜t0+n-1 に s を まん中 そろえで 描く (色 1)
    px = [0] * (n * 8); x0 = (n * 8 - len(s) * 8) // 2
    rows = [[0] * (n * 8) for _ in range(8)]
    for k, c in enumerate(s):
        for y in range(8):
            for x in range(8):
                if FONT[c][y] >> (7 - x) & 1: rows[y][x0 + k * 8 + x] = 1
    for j in range(n):
        a = C + (t0 + j) * 16
        for y in range(8): d[a + y] = sum(rows[y][j * 8 + x] << (7 - x) for x in range(8)); d[a + 8 + y] = 0
for t0, n, s in [(0x80, 6, 'キープ'), (0x90, 6, 'スコア'), (0xa0, 6, 'めじるし'), (0xb0, 6, 'ライン'),
                 (0xd0, 4, 'オフ'), (0xe0, 6, 'ばくだん')]:   # SAVED SCORE GHOST LINES Off BOMBS
    assert all(any(O[C + t * 16:C + t * 16 + 16]) for t in (t0, t0 + n - 1)) and not any(O[C + (t0 + n) * 16:C + (t0 + n) * 16 + 16])
    label(t0, n, s)
R0, R1 = off(BGRLE), off(BGRLE) + 486          # graphics.rle の 中の 「HIGH」「NEXT」 (どちらも 1 字ずつ そのまま 入って いる)
for o, n in [('HIGH', [*'ハイスコア', BLANK]), ('NEXT', [BLANK, BLANK, *'つぎ', BLANK, BLANK])]:
    i = d.find(bytes([BLANK]) + o.encode() + bytes([BLANK]), R0, R1); assert i > 0
    d[i:i + 6] = tiles(n); assert d[R0] not in d[i:i + 6]          # RLE の しるし ($01) と かさならない

# ---------- 3. GAME OVER / YOU WIN (ブロックの 字) → ゲーム オーバー / ゲーム クリア! ----------
G = {                                         # 7 行、# が ブロック (タイル 14)
 'ゲ': ['.#...#.#', '.####...', '#..#....', '...#....', '...#....', '..#.....', '.#......'],
 'ー': ['.....', '.....', '.....', '#####', '.....', '.....', '.....'],
 'ム': ['..#..', '..#..', '.#...', '.#...', '.#.#.', '#...#', '#####'],
 'オ': ['...#.', '#####', '...#.', '..##.', '.#.#.', '#..#.', '..##.'],
 'バ': ['......#.#', '..#.#....', '.#...#...', '.#...#...', '#.....#..', '#.....#..', '.........'],
 'ク': ['.#...', '.####', '#...#', '....#', '...#.', '..#..', '##...'],
 'リ': ['#...#', '#...#', '#...#', '....#', '....#', '...#.', '..#..'],
 'ア': ['#####', '....#', '..#.#', '..##.', '..#..', '..#..', '.#...'],
 '!': ['#', '#', '#', '#', '#', '.', '#'],
}
def blocks(s, y):                              # PrintWordsWithBlocks の データ: x, y, 行ごとに タイル…254, さいごに 255
    rows = ['.'.join(G[c][r] for c in s).rstrip('.') for r in range(7)]
    w = max(len(r) for r in rows); o = bytearray([(32 - w) // 2, y])
    for r in rows: o += bytes(14 if ch == '#' else BLANK for ch in r) + bytes([254])
    o.append(255); assert len(o) <= 255; return bytes(o)
GAME, OVER, CLEAR = blocks('ゲーム', 1), blocks('オーバー', 9), blocks('クリア!', 9)
# GAME OVER の ロゴは 元の 英語の まま (2026-12-09、持ち主の 指示)。YOU WIN だけ 「ゲーム クリア!」に する
free = [off(YOUWIN), off(LOGOEND)]             # 元の YOU WIN の ロゴの 場所
def put(b, where):
    a = where[0]; where[0] += len(b); assert where[0] <= where[1]; d[a:a + len(b)] = b; return cpu(a)
tail = [off(FREE0), off(FREE1)]
fits = len(GAME) + len(CLEAR) <= free[1] - free[0]
aG = put(GAME, free if fits else tail); aC = put(CLEAR, free if fits else tail)
d[free[0]:off(LOGOEND)] = bytes(off(LOGOEND) - free[0])
# 元の ロゴは 1 行ずつ NMI で 書くので 10 フレーム (5 行 + 5 行) かかる。7 行の 字を 同じ ように 書くと 4 フレーム ふえて
# ゲームオーバーの あとの 動きが ずれる。そこで、画面を 消した すぐ あと (画面を 止めて いる 間) に 直接 書き、
# 元の jsr PrintWordsWithBlocks の 場所では 10 フレーム 待つ だけに する。フレームの 数は 元と 同じ
def rows_of(a):                                # 元の ロゴの、書く 行の 数 (254 だけの 行は 書かない)
    i = off(a) + 2; n = k = 0
    while O[i] != 255:
        if O[i] == 254: n += k > 0; k = 0
        else: k += 1
        i += 1
    return n
assert rows_of(GAMEOVER) == rows_of(YOUWIN) == 10
XP, YP = 0xc2, 0xc3                            # printxpos / printypos (文を 書く ときの 一時的な 場所)
L = LOGOADDR
DRAW = bytes([0xa0, 0x00, 0xb1, L, 0x85, XP, 0xc8, 0xb1, L, 0x85, YP, 0xc8,        # x, y を 読む
              0xb1, L, 0xc9, 0xff, 0xf0, 0x27,                                      # ROW: 255 なら おわり
              0xa5, YP, 0x4a, 0x4a, 0x4a, 0x09, 0x20, 0x8d, 0x06, 0x20,              # $2006 ← $20 + y/8
              0xa5, YP, 0x0a, 0x0a, 0x0a, 0x0a, 0x0a, 0x18, 0x65, XP, 0x8d, 0x06, 0x20,   # $2006 ← y*32 + x
              0xb1, L, 0xc8, 0xc9, 0xfe, 0xf0, 0x05, 0x8d, 0x07, 0x20, 0xd0, 0xf4,  # W: 254 まで $2007 へ
              0xe6, YP, 0xd0, 0xd3,                                                 # NEXT: 次の 行
              0x60])
assert len(DRAW) == 58 and DRAW[16] == 0xf0 and DRAW[18 + DRAW[17]] == 0x60 and DRAW[46] == 0xf0 and 48 + DRAW[47] == 53 \
    and DRAW[41] == 0xb1 and 53 + DRAW[52] - 256 == 41 and DRAW[53] == 0xe6 and 57 + DRAW[56] - 256 == 12     # 飛び先の 確かめ
aDRAW = put(DRAW, tail)
BGBUFIDX = 0xa9                                # CommitChange の さいごで 0 に する 変数 (元の ロゴの あとも 0)
assert d.find(bytes([0xa9, 0x01, 0x85, 0x6c, 0xa5, 0x6c, 0xc9, 0x00, 0xd0, 0xfa, 0xa9, 0x00, 0x85, BGBUFIDX, 0x60]), P, C) == off(0x89f1)
WAIT = bytes([0xa2, 10, 0x20, WAITFRAME & 255, WAITFRAME >> 8, 0xca, 0xd0, 0xfa,   # ldx #10 / L: jsr WaitFrame / dex / bne L
              0xa9, 0x00, 0x85, BGBUFIDX, 0x60])                                # lda #0 / sta bgbufidx / rts
aWAIT = put(WAIT, tail)
def drawtwo(a1, a2):                           # jsr ClearScreen → 画面を 止めて a1, a2 を 書く → jmp TurnScreenOn
    ld = lambda a: bytes([0xa9, a & 255, 0x85, L, 0xa9, a >> 8, 0x85, L + 1, 0x20, aDRAW & 255, aDRAW >> 8])
    return bytes([0x20, CLEARSCREEN & 255, CLEARSCREEN >> 8, 0x20, TURNOFF & 255, TURNOFF >> 8, 0xad, 0x02, 0x20]) \
        + ld(a1) + ld(a2) + bytes([0x4c, TURNON & 255, TURNON >> 8])
for old, a2 in [(YOUWIN, aC)]:  # lda #<logo / sta logoaddr / lda #>logo / sta logoaddr+1 / jsr PWWB
    pat = bytes([0xa9, old & 255, 0x85, L, 0xa9, old >> 8, 0x85, L + 1, 0x20, PWWB & 255, PWWB >> 8])
    i = d.find(pat, P, C); assert i > 0 and d.find(pat, i + 1, C) < 0
    d[i + 9:i + 11] = bytes([aWAIT & 255, aWAIT >> 8])
    cs = d.rfind(bytes([0x20, WAITFRAME & 255, WAITFRAME >> 8, 0x20, CLEARSCREEN & 255, CLEARSCREEN >> 8]), i - 48, i)
    assert cs > 0                              # GameOver / YouWin の jsr WaitFrame / jsr ClearScreen
    h = put(drawtwo(aG, a2), tail); d[cs + 4:cs + 6] = bytes([h & 255, h >> 8])

# ---------- 4. 題の 画面に 「にほんごばん (ひこうしき)」 ----------
T = 'にほんごばん (ひこうしき)'; ta = 0x2000 + 26 * 32 + ctr(T)
s = put(tiles(T) + b'\0', tail)
code = bytes([0x20, CLEARSCREEN & 255, CLEARSCREEN >> 8,  # jsr ClearScreen
              0x20, TURNOFF & 255, TURNOFF >> 8,          # jsr TurnScreenOff (NMI も とめる)
              0xad, 0x02, 0x20,                           # lda $2002
              0xa9, ta >> 8, 0x8d, 0x06, 0x20, 0xa9, ta & 255, 0x8d, 0x06, 0x20,
              0xa2, 0x00,                                 # ldx #0
              0xbd, s & 255, s >> 8,                      # L: lda str,x
              0xf0, 0x06,                                 # beq done
              0x8d, 0x07, 0x20, 0xe8,                     # sta $2007 / inx
              0xd0, 0xf5,                                 # bne L
              0x4c, TURNON & 255, TURNON >> 8])           # done: jmp TurnScreenOn (そこの rts で もどる)
assert code[21] == 0xbd and code[26 + code[25]] == 0x4c and 32 + code[31] - 256 == 21     # beq → done、bne → L
h = put(code, tail)
TS = d.find(bytes([0x20, WAITFRAME & 255, WAITFRAME >> 8, 0x20, CLEARSCREEN & 255, CLEARSCREEN >> 8, 0xa9, 0x77, 0x85, LOGOADDR]), P, C)
assert TS > 0 and cpu(TS) == 0x9add                            # TitleScreen の はじめ
d[TS + 4:TS + 6] = bytes([h & 255, h >> 8])

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / ロゴ %d+%d+%d バイト / 後ろの 空き のこり %d バイト'
      % (len(TILES), len(FREE), len(GAME), 0, len(CLEAR), tail[1] - tail[0]))
