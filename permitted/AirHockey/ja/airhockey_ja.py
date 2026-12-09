# Air Hockey (Brandon Thacker、おんがく: Grayson Solis、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 airhockey_ja.py [out.nes]
#
# しくみ
#  - メニューの 文は 8x8 タイルの 表 (air_hockey_data.fab の *_SELECT_TILES、1 つ 64 バイト) なので、
#    同じ 場所に かなの タイル番号を 書く
#  - スプライトの 文 (はんそく・やめる・もういちど・ゴール!!・リプレイ) は メタスプライトの データ ([y, タイル, 色, x] × 枚数)。
#    枚数は かえずに、タイルと 位置だけ 書きかえる。あまった 1 枚は 空の タイル ($FF) に する
#    (1 行の スプライトの 数は 元より ふえない)
#  - 題の 画面の 名前表は NESFab の RLZ (0〜$7F: つぎの 1 バイトを n+2 回、$80〜: n-$7F バイト そのまま、0 で おわり)。
#    ほどいて 「にほんごばん (ひこうしき)」を 足し、もどす。元の 場所には 入らないので PRG の さいごの 空き ($FE00〜) に 置き、
#    ldx #< / ldy #> の ポインタを 直す
#  - かなの 字形 (美咲フォント 8x8) は、背景 ($1000〜) と スプライト ($0000〜) の 空いて いて 使わない タイルに 置く
#  - CPU が 止まる バグの 直し (../fix/airhockey_fix.py) も 同じ ように あてる
#  - かんたんな 英語 (1 PLAYER・2 PLAYER・SCORE・GOALS・COLOR と 色の 名前・PAUSED・
#    GAME OVER・DEMO) は そのまま。ロゴ (AIR HOCKEY)・「© 2025 BLT GAMES」・REV1A も そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(HERE, '..', 'fix'))
import airhockey_fix                           # CPU が 止まる バグの 直し (../fix/airhockey_fix.py)
ROM = os.path.join(HERE, '..', 'original', 'airhockey.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'airhockey_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'a54d650449a987f389cad8ac4da3c90e', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (0〜: スプライト、$1000〜: 背景)
off = lambda a: a - 0x8000 + P
SPR, BG = C, C + 0x1000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
BGMAP = 'BLUESHOCNRDATIGM01234567KPY*- '        # 背景の 字 ($E0〜)
SPMAP = '0123456789PAUSEDGOLTRIMVXCHY!ab '      # スプライトの 字 ($E0〜、a b は ボタンの 絵)

# ---------- RLZ ----------
def unrlz(a):
    i = off(a); o = bytearray()
    while len(o) < 1024:
        b = d[i]; i += 1
        if b < 0x80: o += bytes([d[i]]) * (b + 2); i += 1
        else: o += d[i:i + b - 0x7f]; i += b - 0x7f
    assert d[i] == 0
    return o, i + 1 - off(a)
def rlz(n):
    o = bytearray(); lit = bytearray(); i = 0
    def flush():
        while lit: k = lit[:128]; o.append(0x7f + len(k)); o.extend(k); del lit[:128]
    while i < len(n):
        k = 1
        while i + k < len(n) and n[i + k] == n[i] and k < 129: k += 1
        if k >= 3: flush(); o += bytes([k - 2, n[i]])          # 2 こ だけの くりかえしは そのまま (0 は おわりの しるし)
        else: lit.extend(n[i:i + k])
        i += k
    flush()
    return bytes(o + b'\0')

TITLE = 0xe119                                 # main_title (air_hockey_main.nam)
LEVELS = (0xce79, 0xe40b, 0xd819)              # arcade・retro・space の コート
TREF = off(0xedb2)                             # ldx #<main_title / stx $21 / ldy #>main_title / sty $22
assert d[TREF:TREF + 8] == bytes([0xa2, TITLE & 255, 0x86, 0x21, 0xa0, TITLE >> 8, 0x84, 0x22])
FREE0, FREE1 = 0xfe00, 0xfffa                  # PRG の さいごの 空き (0 で うまって いる)
assert not any(d[off(0xfd77):off(FREE1)])

# ---------- かなの タイル ----------
USED = set(range(0xe0, 0xfe))
for a in (TITLE,) + LEVELS: USED |= set(unrlz(a)[0][:960])
BFREE = [t for t in range(0x100) if t not in USED and not any(d[BG + t * 16:BG + t * 16 + 16])]
SFREE = [t for t in range(0xc0, 0xe0) if not any(d[SPR + t * 16:SPR + t * 16 + 16])]   # スプライトの 字の すぐ 前
BT, ST = {}, {}
def btile(c):                                  # 背景: 元の 字と 同じ 色 3
    if c == ' ': return 0xfd
    if c in BGMAP: return 0xe0 + BGMAP.index(c)
    if c not in BT:
        assert BFREE, '背景の タイルが 足りない'
        t = BFREE.pop(0); BT[c] = t; a = BG + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])
    return BT[c]
def stile(c):                                  # スプライト: 元の 字と 同じ 色 1
    if c == ' ': return 0xff
    if c in SPMAP: return 0xe0 + SPMAP.index(c)
    if c not in ST:
        assert SFREE, 'スプライトの タイルが 足りない'
        t = SFREE.pop(0); ST[c] = t; a = SPR + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)
    return ST[c]

# ---------- 1. メニューの 表 (8 x 8) ----------
def menu(rows_old, rows_new):
    ob = bytes(0xe0 + BGMAP.index(c) for c in ''.join(r.ljust(8) for r in rows_old))
    i = d.find(ob, P, C); assert i > 0 and d.find(ob, i + 1, C) < 0, rows_old[0]
    nb = bytes(btile(c) for c in ''.join(r.ljust(8)[:8] for r in rows_new)); assert len(nb) == 64
    d[i:i + 64] = nb
menu([' THEME', '--------', '', ' ARCADE', '', ' SPACE', '', ' RETRO'],
     [' コート', '--------', '', ' アーケード', '', ' うちゅう', '', ' レトロ'])
menu([' SKILL', '--------', '', ' EASY', '', ' NORMAL', '', ' HARD'],
     [' つよさ', '--------', '', ' かんたん', '', ' ふつう', '', ' むずかしい'])

# ---------- 2. スプライトの 文 (メタスプライト) ----------
def ms(old, new, count=1):                     # old / new: [(x, y, 字)]。同じ 枚数。count: 同じ データの 数
    ob = b''.join(bytes([y & 255, 0xe0 + SPMAP.index(c), 2, x & 255]) for x, y, c in old)
    at = [i for i in range(P, C) if d[i:i + len(ob)] == ob]; assert len(at) == count, (old, at)
    assert len(new) == len(old)
    for i in at: d[i:i + len(ob)] = b''.join(bytes([y & 255, stile(c), 2, x & 255]) for x, y, c in new)
row = lambda s, x0, y: [(x0 + 8 * k, y, c) for k, c in enumerate(s)]
EXIT_OLD = row('EXIT', -16, 24) + row('GAME', -16, 32)
EXIT_NEW = row('ゲームを', -16, 24) + row('やめる', -12, 32) + [(-4, 32, ' ')]
ms(EXIT_OLD, EXIT_NEW, 2)                      # ポーズと ゲームオーバー: Ⓐ EXIT GAME → Ⓐ ゲームを やめる
ms(row('REMATCH', -28, 0), [(-28, 0, ' ')] + row('もういちど', -20, 0) + [(20, 0, ' ')])   # ゲームオーバー: Ⓑ REMATCH
ms(row('TRAP!!', -24, -64), row('はんそく!', -20, -64) + [(20, -64, ' ')])   # 円ばんを 止めすぎ (はんそく)
ms(row('GOAL!!', -24, -64) + row('REPLAY', -24, -56),                       # ゴールの あとの リプレイ
   row('ゴール!!', -20, -64) + [(20, -64, ' ')] + row('リプレイ', -16, -56) + [(-24, -56, ' '), (16, -56, ' ')])

# ---------- 3. 題の 画面 ----------
n, ol = unrlz(TITLE)
assert bytes(n[26 * 32 + 8:26 * 32 + 24]) == bytes([0xfb, 0]) + bytes(0 if c == ' ' else 0xe0 + BGMAP.index(c) for c in '2025 BLT GAMES')   # © 2025 BLT GAMES
s = 'にほんごばん (ひこうしき)'; c0 = (32 - len(s)) // 2
for k, c in enumerate(s): n[25 * 32 + c0 + k] = btile(c) if c != ' ' else 0
nb = rlz(n); assert len(nb) <= FREE1 - FREE0
d[off(FREE0):off(FREE0) + len(nb)] = nb
d[TREF + 1] = FREE0 & 255; d[TREF + 5] = FREE0 >> 8
assert unrlz(FREE0)[0] == n

airhockey_fix.apply(d)                         # CPU が 止まる バグを 直す ($FF20〜)
open(OUT, 'wb').write(d)
print('かな 背景 %d 字 (のこり %d) / スプライト %d 字 (のこり %d) / 題の 名前表 %d → %d バイト ($%04X〜)' % (len(BT), len(BFREE), len(ST), len(SFREE), ol, len(nb), FREE0))
