# Rainfall (Benjamin Bossa、CC0) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは メールで 翻訳の 許可を もらった。
# usage: python3 rainfall_ja.py [out.nes]
#
# しくみ
#  - 文は 0 で おわる ASCII の 文字列 (タイルの 番号 = ASCII)。write_text が そのまま 名前表に 書く
#  - 題の 画面: 「PRESS START TO BEGIN」の かわりの 文字列を PRG の 空き ($9D00〜、0 で うまって いる) に 置く。
#    空白 ($20) で 行 20 の まん中に 「スタートで はじめる」、さらに 空白で 行 24 まで 進めて 「にほんごばん (ひこうしき)」。
#    display_title_screen の assign_16i text_address, press_play_text (lda #< / lda #>) を 新しい 場所に 向ける。
#    画面を 止めて いる あいだに 書くので、フレームの 数は 変わらない。RAM も 使わない
#  - 点の 行の 「MAX  :」 (game_screen_highscore の 表) を 「さいこう :」に
#  - クレジットの 「NES Game:」「Musics  :」 は 同じ 場所 (長さ 以内) に 書きかえ。
#    名前 (Benjamin BOSSA・Thomas PONS) と 「C R E D I T」「R A I N F A L L」 は そのまま
#  - かなの 字形 (美咲フォント 8x8) は 背景の パターン表 ($0000〜) の 空いて いて 使わない タイル ($80〜) に 置く。
#    元の 字と 同じ 色 3 (面 0 と 面 1)
#  - 「R A I N  F A L L」(題)・「SCORE:」・「S T A G E」・「P A U S E」・「G A M E  O V E R」 は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'bin', 'rainfall.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'rainfall_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '8b5ed881df58f067c1e8cb1f88e9d22d', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000                        # NROM-256: PRG 32K ($8000〜)、CHR 8K (0〜: 背景、$1000〜: スプライト)
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 (ソースを ビルドした ラベルと くらべて 確かめた もの) ----------
PRESS, PRESS_REF = 0x99ea, 0x9a32              # press_play_text / display_title_screen の assign_16i
CREDIT_1, CREDIT_2 = 0x98ba, 0x98c4            # credit_1 / credit_2
HISCORE = 0x9c08                               # game_screen_highscore (32 バイト)
TEXT_ADDRESS = 0x5a
FREE0, FREE1 = 0x9d00, 0xfffa                  # PRG の 空き ($9C50〜 は 0)
assert bytes(d[off(PRESS):off(PRESS) + 21]) == b'PRESS START TO BEGIN\0'
assert d[off(PRESS_REF):off(PRESS_REF) + 8] == bytes([0xa9, PRESS & 255, 0x85, TEXT_ADDRESS, 0xa9, PRESS >> 8, 0x85, TEXT_ADDRESS + 1])
assert bytes(d[off(CREDIT_1):off(CREDIT_1) + 10]) == b'NES Game:\0'
assert bytes(d[off(CREDIT_2):off(CREDIT_2) + 10]) == b'Musics  :\0'
assert bytes(d[off(HISCORE):off(HISCORE) + 7]) == b'\0MAX\0\0\x21'
assert not any(d[off(0x9c50):off(FREE1)])

# ---------- かなの タイル ----------
FREE = list(range(0x80, 0x100))                # 空いて いて どの 画面でも 使わない
assert not any(d[C + 0x80 * 16:C + 0x100 * 16])
TILES = {}
ORIG = d[C:C + 0x1000]                         # 元の パターン表 0 (字が あるか どうかを 見る)
def tile(c):
    if c == ' ': return 0x20                     # 空白
    if c.isascii() and any(ORIG[ord(c) * 16:ord(c) * 16 + 16]):
        return ord(c)                            # 元の 字 (ASCII と 同じ 番号)。( ) は 元の 字に ないので かなと 同じく 足す
    if c not in TILES:
        assert FREE, 'タイルが 足りない'
        t = TILES[c] = FREE.pop(0); a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])      # 色 3
    return TILES[c]
def text(s): return bytes(tile(c) for c in s) + b'\0'

# ---------- 1. 題の 画面 ----------
START = 0x2000 + 20 * 32 + 6                   # 元の 「PRESS START TO BEGIN」の 書き始め (行 20、列 6)
A, B = 'スタートで はじめる', 'にほんごばん (ひこうしき)'
a_at = 0x2000 + 20 * 32 + (32 - len(A)) // 2   # 行 20、まん中
b_at = 0x2000 + 24 * 32 + (32 - len(B)) // 2   # 行 24、まん中
s = ' ' * (a_at - START) + A
s += ' ' * (b_at - START - len(s)) + B
t = text(s); assert len(t) <= 0x100            # write_text は Y で 数える
assert FREE0 + len(t) <= FREE1
d[off(FREE0):off(FREE0) + len(t)] = t
d[off(PRESS_REF) + 1] = FREE0 & 255; d[off(PRESS_REF) + 5] = FREE0 >> 8

# ---------- 2. 点の 行の 「MAX  :」 ----------
d[off(HISCORE) + 1:off(HISCORE) + 6] = bytes(tile(c) for c in 'さいこう ')

# ---------- 3. クレジットの 見出し (名前は そのまま) ----------
for at, new in ((CREDIT_1, 'ゲーム     :'), (CREDIT_2, 'おんがく    :')):
    t = text(new); assert len(t) == 10
    d[off(at):off(at) + 10] = t

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / PRG の 空き 使った %d バイト' % (len(TILES), len(FREE), len(text(s))))
