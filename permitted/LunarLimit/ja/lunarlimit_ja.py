# Lunar Limit (Pubby、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 翻訳の 許可を もらった。
# usage: python3 lunarlimit_ja.py [out.nes]
#
# しくみ
#  - この ゲームの 文字は ぜんぶ スプライト (パターン表 1 = $1000〜)。背景の パターン表 0 は
#    256 まい ぜんぶ 「点の 絵」 に 使って いるので、さわらない
#  - 「GAME OVER」 は スプライトの タイル 8 まい ($6C〜$6F が 上の 行、$7C〜$7F が 下の 行)。
#    同じ タイルに 「ゲーム」 / 「オーバー」 を 描きなおす (色 3、元の 字と 同じ)
#  - ロゴ 「LUNAR LIMIT」 ($68〜$6B・$78〜$7B)、点の 数字、S・B・R の アイコンは そのまま
#  - 題の 画面 (menu = 1 の とき だけ): prepare_game_sprites の 中の jsr prepare_menu_sprites を
#    PRG の 空き ($F000〜、$FF で うまって いる) の 小さな 手続きに 向けて、元の 手続きの あとに
#    ロゴの 下へ 「にほんごばん」 / 「(ひこうしき)」 の スプライト 13 まいを 足す。
#    題の 画面の スプライトは 元が 32 まい なので、足しても 45 まい (64 まいに 入る)。
#    1 行は 7 まい まで なので、横に 8 まい ならぶ 上限にも かからない。
#    RAM は 使わない (A・X・Y だけ。Y は スタックに 取って おいて もどす)
#  - かなの 字形 (美咲フォント 8x8) は、パターン表 1 の 空いて いて どこでも 使わない タイル ($A0〜) に 置く
#    (元の ROM を でたらめな ボタンで 6 万 フレーム 動かして、$87 より 上の タイルは 出ない ことを 確かめた)
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'lunarlimit.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'lunarlimit_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '1949dfe158787352cf8f33c07b35ba25', '元の ROM が ちがう'
P = 16                                         # NROM: PRG 32K ($8000〜)、CHR 8K
SPR = 16 + 0x8000 + 0x1000                     # スプライトの パターン表 (PPUCTRL_SPR_PT_1000)
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (ソースと くらべて 確かめた もの) ----------
MENU_SPR = 0x9907                              # prepare_menu_sprites
CALL = 0x9886                                  # prepare_game_sprites の 中の jsr prepare_menu_sprites
MENU = 0x060d                                  # menu (0 = あそぶ、1 = 題、2〜38 = ゲームオーバー)
OAM = 0x0200                                   # CPU_OAM
FREE0, FREE1 = 0xf000, 0xfffa                  # PRG の 空き
assert d[off(MENU_SPR):off(MENU_SPR) + 11] == bytes([0xad, 0x0d, 0x06, 0xd0, 0x01, 0x60, 0xc9, 0x01, 0xf0, 0x03, 0x4c])
assert d[off(CALL):off(CALL) + 3] == bytes([0x20, MENU_SPR & 255, MENU_SPR >> 8])
assert set(d[off(FREE0):off(FREE1)]) == {0xff}

def put(t, rows):                              # 色 3 (面 0 と 面 1 の 両方)
    a = SPR + t * 16
    d[a:a + 8] = bytes(rows); d[a + 8:a + 16] = bytes(rows)

def strip(s, tiles):
    """s を 幅 8*len(tiles) の 帯に まん中 よせで 描いて、tiles に 切って 置く"""
    w = 8 * len(tiles); x0 = (w - 8 * len(s)) // 2
    bits = [0] * 8                             # 行ごとの ビット (左が 上位)
    for i, c in enumerate(s):
        for y in range(8):
            bits[y] |= FONT[c][y] << (w - 8 - (x0 + 8 * i))
    for k, t in enumerate(tiles):
        put(t, [(bits[y] >> (w - 8 - 8 * k)) & 255 for y in range(8)])

# ---------- 1. 「GAME OVER」 → 「ゲーム」 / 「オーバー」 ----------
strip('ゲーム', [0x6c, 0x6d, 0x6e, 0x6f])
strip('オーバー', [0x7c, 0x7d, 0x7e, 0x7f])

# ---------- 2. 題の 画面に 「にほんごばん」 / 「(ひこうしき)」 ----------
FREE = list(range(0xa0, 0xc0))
assert not any(d[SPR + 0xa0 * 16:SPR + 0xc0 * 16])
TILES = {}
def tile(c):
    if c not in TILES:
        TILES[c] = FREE.pop(0); put(TILES[c], FONT[c])
    return TILES[c]

LINES = [('にほんごばん', 136), ('(ひこうしき)', 146)]   # ロゴは y 111 と 120 (x 112〜143)
ATTR = 1                                       # パレット 1 (白、ロゴの 上の 行と 同じ)
tbl = b''
for s, y in LINES:
    x0 = 128 - 4 * len(s)
    for i, c in enumerate(s):
        tbl += bytes([y, tile(c), ATTR, x0 + 8 * i])
N = len(tbl)
assert N // 4 == 13

code = bytes([0x20, MENU_SPR & 255, MENU_SPR >> 8,      # jsr prepare_menu_sprites
              0xad, MENU & 255, MENU >> 8,              # lda menu
              0xc9, 0x01,                               # cmp #1
              0xd0, 0x00,                               # bne done (あとで うめる)
              0x98, 0x48,                               # tya / pha
              0xa0, 0x00])                              # ldy #0
loop_at = FREE0 + len(code)
TBL = None
body = bytearray()
for k in range(4):
    body += bytes([0xb9, 0, 0, 0x9d, (OAM + k) & 255, (OAM + k) >> 8])   # lda TBL+k,y / sta OAM+k,x
body += bytes([0xe8, 0xe8, 0xe8, 0xe8, 0xc8, 0xc8, 0xc8, 0xc8,          # inx*4 / iny*4
               0xc0, N, 0xd0, 0x00,                                      # cpy #N / bne loop
               0x68, 0xa8])                                              # pla / tay
done = bytes([0x60])                                                     # done: rts
blob = bytearray(code + body + done)
TBL = FREE0 + len(blob)
for k in range(4):
    a = TBL + k; i = len(code) + 6 * k
    blob[i + 1] = a & 255; blob[i + 2] = a >> 8
bne_loop = len(code) + len(body) - 3                                     # bne の オペランド
blob[bne_loop] = (loop_at - (FREE0 + bne_loop + 1)) & 255
done_at = len(code) + len(body)
blob[9] = done_at - 10                                                   # bne done
blob += tbl
assert FREE0 + len(blob) <= FREE1
d[off(FREE0):off(FREE0) + len(blob)] = blob
d[off(CALL):off(CALL) + 3] = bytes([0x20, FREE0 & 255, FREE0 >> 8])

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), len(blob)))
