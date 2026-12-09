# FINes (Adam Gastineau、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 fines_ja.py [out.nes]
#
# しくみ
#  - 文は PRG の $F2F9〜$F6E9 に 「文字の ならび」 (長さは コードの 中の 数) で 入って いる。
#    画面に 出す ときは 1 字ずつ 「字 - $10」 を タイル番号に する (` = $60 は 改行)。
#    どの 訳も 元と 同じ 長さ (足りない ぶんは 空白) に して、同じ 場所に 書く。コードは かえない。
#    空白の 置き方で、左 よせ・右 よせ・まん中 よせ (お店の 名前、ゲームオーバー) を 元と 同じ 見た目に する
#  - CNROM で CHR は 4 バンク。背景は パターン表 1 ($1000〜)。
#    バンク 1 = メニュー (さかな・きろく・おみせ・ゲームオーバー)、バンク 0/2/3 = 題の 画面と すいそう
#    (2/3 は 水草が ゆれる 絵だけ ちがう)。かなの 字形 (美咲フォント 8x8) は バンクごとに、
#    そこで 使わなく なった 英字の タイル、空いた タイル、その バンクの 画面に 出ない 水草の 絵の タイル に 置く
#    (どの タイルが 出るかは、元の ROM を 長い 時間 でたらめに 動かして 調べた)。
#    1 つの 文は 1 つの バンクの 画面だけで 出るので、その バンクの かなの 番号で 書く
#  - 題の 画面: 上の 帯を 書く おそい ループを 速い ループに して、その あまった 時間で 「にほんごばん (ひこうしき)」を 書く。
#    待ちで うめて 元と 同じ サイクル数に する ので、画面を 書く 時間は 元と 同じ。
#    手続きと 文は PRG の 空き ($F700〜、0 で うまって いる) に 置く
#  - ロゴ (FINes)、「NESDev Comp 2021 Edition」、「Music by Erithe」、かんたんな 英語
#    (Page・Day・Back・H:・CO2:) は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'fines.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'fines_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'ee6d6e24e0dcf659da8b919fda3eb853', '元の ROM が ちがう'
O = bytes(d)
P, C = 16, 16 + 0x8000                        # CNROM: PRG 32K ($8000〜)、CHR 8K x 4
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
bg = lambda b, t: C + b * 0x2000 + 0x1000 + t * 16          # バンク b の 背景タイル t
empty = lambda b, t: d[bg(b, t):bg(b, t) + 16] == bytes([0xff] * 8 + [0] * 8) or not any(d[bg(b, t):bg(b, t) + 16])

# ---------- 元の ROM の 場所 (Millfork の ソースと くらべて 確かめた もの) ----------
FREE0, FREE1 = 0xf700, 0xfffa                  # $F6E0〜$F6EE は 起動の とき RAM ($0300〜) に 写す 初めの 値 (0 も ある) なので さける
assert d[off(0xbae4):off(0xbae4) + 5] == bytes([0xa9, 0xe0, 0x85, 0x00, 0xa9]) and d[off(0xbb08):off(0xbb08) + 3] == bytes([0xbd, 0xdf, 0xf6])
assert not any(d[off(0xf6ef):off(FREE1)])

# ---------- かなの タイル ----------
# 元の ROM で、その バンクの 画面に 出る ことが ない タイル (letters は 英字で、訳したら 使わなく なる もの)
LETTERS = [t for t in range(0x31, 0x4b)] + [t for t in range(0x51, 0x6b)]
KEEP = {1: 'Page Day Back H: CO2:', 0: 'NESDev Comp 2021 Edition Music by Erithe H:'}   # 英語の まま 出る 文
PLANT1 = list(range(0xa0, 0xa6)) + list(range(0xb1, 0xcd)) + list(range(0xd7, 0xf0))  # バンク 1 では 出ない 水草の 絵
def pool(bank, banks):
    keep = {ord(c) - 0x10 for c in KEEP[bank]}
    p = [t for t in (0x2e, 0x2f, 0x30, 0x6b, 0x6c, 0x6d, 0x6e, 0x6f, 0x8f, 0x99, 0x9a, 0x9b, 0x9c, 0x9d, 0x9e, 0x9f)
         if all(empty(b, t) for b in banks)]
    p += [t for t in LETTERS if t not in keep]
    if bank == 1: p += PLANT1
    return p
FREE = {1: pool(1, [1]), 0: pool(0, [0, 2, 3])}
BANKS = {1: [1], 0: [0, 2, 3]}
TILES = {1: {}, 0: {}}
def tile(c, bank):
    if c == ' ': return 0x10
    if c in ':/.' or c.isdigit() or c in KEEP[bank]: return ord(c) - 0x10   # 元の 字
    if c not in TILES[bank]:
        assert FREE[bank], 'タイルが 足りない'
        t = FREE[bank].pop(0); TILES[bank][c] = t
        for b in BANKS[bank]:
            a = bg(b, t); d[a:a + 8] = bytes([0xff] * 8); d[a + 8:a + 16] = bytes(FONT[c])   # 元の 字と 同じ (地 = 色 1、字 = 色 3)
    return TILES[bank][c]
def enc(s, bank):
    o = bytes(0x60 if c == '`' else tile(c, bank) + 0x10 for c in s)
    assert all(b != 0x60 for b, c in zip(o, s) if c != '`')
    return o

# ---------- 文 ----------
def put(a, old, new, bank):
    ob = old.encode('ascii'); assert O[off(a):off(a) + len(ob)] == ob, (hex(a), old)
    assert len(new) == len(ob), (old, new, len(new), len(ob))
    d[off(a):off(a) + len(ob)] = enc(new, bank)
L = lambda s, n: s.ljust(n)                                      # 左 よせ
R = lambda s, n: s.rjust(n)                                      # 右 よせ (draw_text_right)
def Cw(s, n, w):                                                 # まん中 よせ (幅 w で n 字 として まん中に 書かれる)
    lp = (w - len(s)) // 2 - (w - n) // 2; assert 0 <= lp <= n - len(s); return (' ' * lp + s).ljust(n)
def C2(a, b, old, w):                                            # 2 行の まん中 よせ (` で 改行)。
    i = old.index('`'); n = len(old)                             # 改行の 場所も 元と 同じに する (字を さがす 回数が 同じ → 時間も 同じ)
    return Cw(a, i, w) + '`' + Cw(b, n - 1 - i, w)

S1 = [  # バンク 1 (メニュー)
    # きろく
    (0xf41b, 'Aquarium statistics', Cw('すいそうの ようす', 19, 19)),     # 下の 「Page 1/2」と まん中を そろえる
    (0xf61b, 'Ammonia:', L('アンモニア:', 8)),
    (0xf414, 'Oxygen:', L('さんそ:', 7)),
    (0xf409, 'Total time:', L('じかん:', 11)),
    (0xf66c, 'Total fish:', L('さかなの かず:', 11)),
    (0xf535, 'Total plants:', L('みずくさの かず:', 13)),
    (0xf3ec, 'Income:', L('しゅうにゅう:', 7)),
    (0xf37f, 'Expenses:', L('ししゅつ:', 9)),
    (0xf65a, 'Sales:', L('うりあげ:', 6)),
    (0xf660, 'Daily bonus:', L('まいにちの ボーナス:', 12)),
    # さかなを 見る
    (0xf4d8, 'Owned Fish: Page ', R('かっている さかな Page ', 17)),
    (0xf31b, 'Owned Fish: None', Cw('さかなは いません', 16, 16)),
    (0xf2fd, 'Dead', L('しんだ', 4)),
    (0xf388, 'Sex: ', L('', 5)),
    (0xf333, 'Male', L('オス', 4)),
    (0xf4fa, 'Female', L('メス', 6)),
    (0xf6b6, 'Age:', L('とし:', 4)),
    (0xf697, 'Owned for:', L('かってから:', 10)),
    (0xf46d, ' days', L('にち', 5)),                            # 1 の ときは さいごの 1 字を けす ので、さいごは 空白
    (0xf64d, 'Coloring:', L('いろ:', 9)),
    (0xf572, 'Dull', R('くすんだ', 4)),
    (0xf5f2, 'Fair', R('まあまあ', 4)),
    (0xf52b, 'Average', R('ふつう', 7)),
    (0xf38d, 'Colorful', R('きれい', 8)),
    (0xf39f, 'Vibrant', R('あざやか', 7)),
    (0xf5eb, 'Source:', L('どこから:', 7)),
    (0xf4a0, 'Purchased', R('おみせ', 9)),
    (0xf301, 'Bred', R('うまれた', 4)),
    (0xf6ba, 'Health:', L('けんこう:', 7)),
    (0xf398, 'Hunger:', L('おなか:', 7)),
    (0xf474, 'Deceased', R('しんでいる', 8)),
    (0xf517, 'Sell ', L('  うる', 5)),                           # うしろに お金の しるし (スプライト) と ねだん
    (0xf45e, 'Dispose', L('すいそうから', 7)),
    (0xf47f, 'of body', L('だす', 7)),
    # おみせ
    (0xf5f6, 'Fish', L('さかな', 4)),
    (0xf5ff, 'Plants', Cw('みずくさ', 6, 6)),
    (0xf50d, 'Any', 'どれか'),                                  # オスか メスかは えらべない ねだん
    (0xf5fc, 'M/F', 'えらぶ'),                                  # オスか メスかを えらぶ ねだん
    (0xf5c4, 'Coming`soon', C2('じゅんび', 'ちゅう', 'Coming`soon', 8)),
    (0xf596, 'No room', 'ばしょが ない'),
    # さかなと 水草の 名前 (お店では 幅 8 の まん中、さかなの 一らんでは 左 よせ)
    (0xf32b, 'Tetra', Cw('テトラ', 5, 8)),
    (0xf312, 'Rasbora', Cw('ラスボラ', 7, 8)),
    (0xf2f9, 'Cory', Cw('コリ', 4, 8)),
    (0xf6a1, 'Betta', Cw('ベタ', 5, 8)),
    (0xf30b, 'Anubias', Cw('アヌビアス', 7, 8)),
    (0xf4b8, 'M. Sword', Cw('ミクロソード', 8, 8)),
    (0xf3df, 'Rotala', Cw('ロタラ', 6, 8)),
    (0xf43d, 'S.taria', Cw('サジタリア', 7, 8)),
    (0xf3fb, 'A. Sword', Cw('アマゾンソード', 8, 8)),
    (0xf507, 'Marimo', Cw('マリモ', 6, 8)),
    # ゲームオーバー (幅 32 の まん中)
    (0xf449, 'Better luck next time', Cw('ざんねん! また がんばろう', 21, 32)),
    (0xf677, 'High ammonia harms`fish the most', C2('アンモニアが おおいと', 'さかなが よわるよ', 'High ammonia harms`fish the most', 32)),
    (0xf546, 'Oxygen levels need to`be kept within a range', C2('さんその りょうは', 'おおすぎず すくなすぎず', 'Oxygen levels need to`be kept within a range', 32)),
]
S0 = [  # バンク 0/2/3 (すいそう)
    (0xf3ac, 'Spectating aquarium', (' ' * 4 + 'すいそうを ながめる').ljust(19)),   # 下の 行 (ST+SE で もどる) と 中心を そろえる
    (0xf510, 'to exit', L('で もどる', 7)),
    (0xf4ed, 'Placing plant', Cw('みずくさを おく', 13, 32)),
]
for a, old, new in S1: put(a, old, new, 1)
for a, old, new in S0: put(a, old, new, 0)

# ---------- 題の 画面に 「にほんごばん (ひこうしき)」 ----------
# 上の 帯 (タイル $01 を 64 こ) を 書く ループ ($85EB〜$8602、1 回 20 サイクル) を、速い ループ (9 サイクル) に して、
# あまった 時間で 行 12 に 文を 書く。のこりは 待ちで うめて、元と ぴったり 同じ サイクル数 (1307) に する。
# (画面を 書く 時間が ふえると、ゲームオーバーの あと 題に もどる ときに 1 フレーム おくれる ことが あった)
NOTE = 'にほんごばん (ひこうしき)'
nb = bytes(b - 0x10 for b in enc(NOTE, 0))                     # タイル番号 そのまま
NT = 0x2000 + 12 * 32 + (32 - len(NOTE)) // 2                   # 行 12 の まん中
TOP0, TOP1 = 0x85eb, 0x8603
assert d[off(TOP0):off(TOP1)] == bytes.fromhex('a900a220205588a90085d7a9018d0720e6d7a5d7c940d0f3')
def code(t, n):
    return bytes([
        0xa9, 0x00, 0xa2, 0x20, 0x20, 0x55, 0x88,              # lda #0 / ldx #$20 / jsr ppu_set_addr ($2000)   24
        0xa9, 0x01, 0xa2, 0x40,                                 # lda #1 / ldx #64                                4
        0x8d, 0x07, 0x20, 0xca, 0xd0, 0xfa,                     # L: sta $2007 / dex / bne L                    575
        0xa9, NT & 255, 0xa2, NT >> 8, 0x20, 0x55, 0x88,        # 行 12 へ                                       24
        0xa2, 0x00,                                             # ldx #0                                          2
        0xbd, t & 255, t >> 8, 0x8d, 0x07, 0x20,                # L2: lda 文,x / sta $2007
        0xe8, 0xe0, len(nb), 0xd0, 0xf5,                        #     inx / cpx #n / bne L2                      209
        0xa9, 0x40, 0x85, 0xd7,                                 # lda #$40 / sta $D7 (元の ループの おわりと 同じ)   5
        0xa2, n, 0xca, 0xd0, 0xfd, 0xea,                        # ldx #n / W: dex / bne W / nop               5n+3
        0x4c, TOP1 & 255, TOP1 >> 8])                           # jmp $8603                                       3
CYC = 1307                                                      # 元の $85EB〜$8602 (24 + 5 + 63*20 + 18)
WAIT = CYC - (3 + 24 + 4 + 575 + 24 + 2 + 209 + 5 + 3)          # jmp (3) で 入る ぶんも 足す
assert (WAIT - 3) % 5 == 0; N = (WAIT - 3) // 5
blob = code(FREE0 + len(code(0, 0)), N) + nb
assert FREE0 >> 8 == (FREE0 + len(blob) - 1) >> 8     # ループが ページを またがない (サイクルが ふえない)
d[off(FREE0):off(FREE0) + len(blob)] = blob
d[off(TOP0):off(TOP0) + 3] = bytes([0x4c, FREE0 & 255, FREE0 >> 8])        # jmp 新しい 手続き (のこりは 通らない)

open(OUT, 'wb').write(d)
print('かな バンク1: %d 字 (のこり %d) / バンク0: %d 字 (のこり %d) / PRG の 空き 使った %d バイト' % (
    len(TILES[1]), len(FREE[1]), len(TILES[0]), len(FREE[0]), len(blob)))
