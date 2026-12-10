# ZorchenRunner (runner.nes、Zorchenhimer、MIT) の 文字を 日本語 (かな) に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者 (Nick / Zorchenhimer) からは メールで 翻訳の 許可を もらった。
# usage: python3 runner_ja.py [out.nes]
#
# しくみ
#  - この ゲームの 文字は ほとんど 「絵」 (CHR の タイルに 書いた 字の 列) で、コードが その タイルを
#    順に ならべて 書く。だから 字の 列の タイルを かなの 絵に 書きかえる (タイル番号も 長さも 元の まま)
#    * CHR 0 ($0000〜、絵の 表 0):  Paused / High Scores / Level Seed / Press Start / Select to Retry
#    * CHR 0 ($1000〜、絵の 表 1):  題の メニュー 4 つ
#    * CHR 1 ($1000〜):              クレジットの 見出し (Player, garbage can, … / Music by)
#    かなは 1 字 8 ドット。字の 列の 中で まんなかに なるよう ドット 単位で ずらして 置く
#  - ハイスコアの 見出しの 列 (固定バンク $CA4A) の 10 こめの タイル $39 (HUD の 「Score」 の S。
#    元の ROM では 見出しの おわりに 「S」 が 出て いた) を 空白 $00 に する
#  - 題の 画面に 「にほんごばん (ひこうしき)」 を 足す: 空いた タイル (表 1 の $B0〜$BD) に 字を 置き、
#    題の 画面を 0 で うめる ループを、同じ サイクル数で 19 行めに その タイルを 書く ルーチン
#    (固定バンクの 空き $F700〜) に おきかえる (下の 説明を 見よ)。RAM・音は 元と 同じ (検査ずみ)
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'runner.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'runner_ja.nes')
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '1b208eb0cd261f343aedb36210a54c6a', '元の ROM が ちがう'
assert d[4] == 4 and d[5] == 2 and ((d[6] >> 4) | (d[7] & 0xf0)) == 1   # MMC1, PRG 64K, CHR 16K
P, C = 16, 16 + 4 * 0x4000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
def fix(a): return P + 3 * 0x4000 + (a - 0xC000)          # 固定バンク (bank 3) の アドレス → ファイル位置

# ----------------------------------------------------------------------
# 字の 列を 描く
# ----------------------------------------------------------------------
def glyph(c):
    if c == ' ': return [0] * 8
    return FONT[c]
def get_block(chr_off, t0, w, h=1):
    """タイル t0 から 横 w まい × 縦 h 行 (1 行 16 タイル) の 絵を pix[y][x] (0〜3) に する"""
    pix = [[0] * (w * 8) for _ in range(h * 8)]
    for r in range(h):
        for k in range(w):
            a = C + chr_off + (t0 + r * 16 + k) * 16
            for y in range(8):
                for x in range(8):
                    pix[r * 8 + y][k * 8 + x] = (d[a + y] >> (7 - x) & 1) | (d[a + 8 + y] >> (7 - x) & 1) << 1
    return pix
def put_block(chr_off, t0, pix):
    h, w = len(pix) // 8, len(pix[0]) // 8
    for r in range(h):
        for k in range(w):
            a = C + chr_off + (t0 + r * 16 + k) * 16
            for y in range(8):
                lo = hi = 0
                for x in range(8):
                    v = pix[r * 8 + y][k * 8 + x]
                    lo = lo << 1 | (v & 1); hi = hi << 1 | (v >> 1)
                d[a + y] = lo; d[a + 8 + y] = hi
def text_width(text, space=8): return sum(space if c == ' ' else 8 for c in text)
def draw(pix, text, color, x0, y0=0, space=8):
    x = x0
    for c in text:
        if c == ' ': x += space; continue
        g = glyph(c)
        for y in range(8):
            for i in range(8):
                if g[y] >> (7 - i) & 1: pix[y0 + y][x + i] = color
        x += 8
    assert x <= len(pix[0]), (text, x)
def strip(chr_off, t0, n, text, color, align='center', shift=None):
    """タイル t0 から n まい (1 行) を 消して、text を color (1〜3) で 描く"""
    W = n * 8; tw = text_width(text)
    assert tw <= W, (text, tw, W)
    x0 = shift if shift is not None else (0 if align == 'left' else (W - tw) // 2)
    pix = [[0] * W for _ in range(8)]
    draw(pix, text, color, x0)
    put_block(chr_off, t0, pix)

T0, T1, CR = 0x0000, 0x1000, 0x3000           # CHR 0 の 表 0、表 1、CHR 1 の 表 1

# 題の メニュー (表 1、色 1、左 そろえ。長さは 元の まま: 9, 9, 9, 6)
strip(T1, 0x7F, 9, 'スタート', 1, 'left')                 # Start Game
strip(T1, 0x70, 9, 'シードを いれる', 1, 'left')          # Enter Seed
strip(T1, 0x67, 9, 'ハイスコア', 1, 'left')               # High Scores
strip(T1, 0x79, 6, 'クレジット', 1, 'left')               # Credits
# 題の 画面に 足す 文 (表 1 の 空き $B0〜$BD、色 3)
SUB_T, SUB_N = 0xB0, 14
for t in range(SUB_T, SUB_T + SUB_N):
    assert d[C + T1 + t * 16: C + T1 + t * 16 + 16] == bytes(16), '空きでは ない'
strip(T1, SUB_T, SUB_N, 'にほんごばん (ひこうしき)', 3)

# ゲーム中 (表 0)
strip(T0, 0x09, 5, 'ポーズ', 1)                           # Paused (スプライト 5 こ)
strip(T0, 0x44, 8, 'コースの シード', 2, 'left')          # Level Seed
# ハイスコア 画面の 見出し: 列は $30〜$39 の 10 タイル。$39 (Score の S) を 空白に して まんなかに
hdr = fix(0xCA4A)
assert bytes(d[hdr:hdr + 32]) == bytes([3] * 6 + [0] * 6 + list(range(0x30, 0x3A)) + [0] * 4 + [3] * 6)
d[hdr + 21] = 0x00
strip(T0, 0x30, 9, 'ハイスコア', 1, shift=(80 - 40) // 2)  # High Scores
# ゲームオーバー
strip(T0, 0xD0, 10, 'スタートを おしてね', 1)             # Press Start
strip(T0, 0xE0, 12, 'セレクトで リトライ', 2)             # Select to Retry

# クレジット (CHR 1 の 表 1)
# $A0〜$DF は 横 16 × 縦 4 タイルの 1 まいの 絵。元の 字は タイルの 行に そろって いない:
#   y 0〜7 「Player, garbage can,」 (色 2)、y 11〜17 「and truck sprites by」 (色 2)、y 20〜26 「MihaBrumecArt」 (色 1)
#   色 2 の 点 (上の 2 行) を ぜんぶ 消して、同じ 高さに かなを 描く。名前 (色 1) は そのまま
blk = get_block(CR, 0xA0, 16, 4)
assert sum(v == 2 for row in blk[18:] for v in row) == 0
blk = [[0 if v == 2 else v for v in row] for row in blk]
for y0, t in ((0, 'プレイヤー、ゴミばこ、'), (10, 'トラックの え')):   # Player, garbage can, / and truck sprites by
    draw(blk, t, 2, (128 - text_width(t)) // 2, y0)
put_block(CR, 0xA0, blk)
strip(CR, 0x09, 7, 'おんがく', 3, shift=8)                # Music by (画面の まんなかに)

# ----------------------------------------------------------------------
# 題の 画面に 「にほんごばん (ひこうしき)」 を 書く
#  InitTitle の はじめに 「$2180〜$23BF (18 行) を 0 で うめる」 ループが ある ($C186〜$C1EC、2397 サイクル)。
#  これを 同じ 576 回 書く ルーチン ($F700〜) に おきかえ、19 行めの 9〜22 れつめ だけ 0 の かわりに
#  タイル $B0〜$BD を 書く。サイクル数を 元と ぴったり 同じに する (2397)。
#  (ゲームオーバーから 題に もどる ときは、この 初期化が NMI の 中で 動き、その あとで 音の ドライバが
#   よばれる。書く 量を ふやすと 音の レジスタを 書く 時刻が ずれて 波形の 位相が かわるため)
#  おわった ときの A=0, X=0, フラグ (Z=1, N=0, C は そのまま) も 元と 同じ。
# ----------------------------------------------------------------------
LOOP, BACK, NEW = 0xC186, 0xC1ED, 0xF700
o = fix(LOOP)
assert d[fix(0xC17C):o] == bytes.fromhex('a9218d0620a9808d0620')          # $2180 を セット
assert d[o:fix(BACK)] == bytes.fromhex('a900a212') + bytes.fromhex('8d0720') * 32 + bytes([0xCA, 0xD0, 0x9D])
ORIG_CYC = 2 + 2 + 18 * (32 * 4 + 2 + 3) - 1                              # 分岐は ページを またがない
assert (LOOP + 4) >> 8 == BACK >> 8
assert d[fix(0xF687):fix(0xFFFA)] == b'\xff' * (0xFFFA - 0xF687)
STA = bytes([0x8D, 0x07, 0x20])                                           # sta $2007
code = bytearray([0xA9, 0x00]); cyc = 3 + 2                              # (jmp NEW) / lda #0
code += STA * (7 * 32 + 9); cyc += (7 * 32 + 9) * 4                       # 12〜18 行め、19 行めの 0〜8
code += bytes([0xA2, SUB_T]); cyc += 2                                    # ldx #$B0
code += bytes([0x8E, 0x07, 0x20, 0xE8]) * SUB_N; cyc += SUB_N * 6        # stx $2007 / inx
code += STA * (32 - 9 - SUB_N); cyc += (32 - 9 - SUB_N) * 4              # 19 行めの のこり
code += bytes([0xA2, 10]); cyc += 2                                       # ldx #10 (20〜29 行め)
lp = NEW + len(code)
code += STA * 32 + bytes([0xCA, 0xD0, (-(32 * 3 + 3)) & 255]); cyc += 10 * (32 * 4 + 5) - 1
assert lp >> 8 == (NEW + len(code)) >> 8                                  # 分岐が ページを またがない
pad = ORIG_CYC - (cyc + 3)                                                # のこりを nop で うめる
assert pad >= 0 and pad % 2 == 0, pad
code += bytes([0xEA]) * (pad // 2)
code += bytes([0x4C, BACK & 255, BACK >> 8])                              # jmp $C1ED
assert NEW + len(code) <= 0xFFFA
d[fix(NEW):fix(NEW) + len(code)] = code
d[o:o + 3] = bytes([0x4C, NEW & 255, NEW >> 8])                           # lda #0 → jmp $F700

open(OUT, 'wb').write(d)
print(OUT, hashlib.md5(d).hexdigest())
