# Feline Flood Fiasco (IGW Games / Sarah Parker、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 felineflood_ja.py [out.nes]
#
# しくみ
#  - NROM (PRG 32K・CHR 8K)。文字の タイルは 「文字コード + $60」 ($80〜$DF が ASCII)
#  - 題・あそびかた・おわりの 3 画面は、PRG に 名前表 (32x30 + 属性) が そのまま 入って いる (Retro Puzzle Maker の データ)。
#    その 中の 字を 書きかえる
#  - かちの 画面と ポーズの 文は、put_str に わたす 0 で おわる 文字列 (タイル - $60 を 入れる)。同じ 長さの 中で 書きかえる
#    (「Your time:」の あとに 時間を 書くので、その 文字列は 長さを 変えない)
#  - 元の ゲームは 背景も スプライトも パターン表 0 を 使い、パターン表 1 は まるごと 空。そこへ 表 0 を 写して、背景だけ 表 1 に 向ける
#    (始めに $2000 へ 書く 値 $80 → $90)。表 0 は 元の まま なので スプライト (主人公・ねこ・数字) は 変わらない
#  - かなと「使」の 字形 (美咲フォント 8x8) は、表 1 の 主人公の 絵 ($40〜$7F、背景では 使わない) と、
#    日本語に したあと 使わない ASCII、空の タイルに 描く。元の 字と 同じ 色 3 (面 0 と 1)
#  - うごけない ときに 上に 出る 「Stuck? ...」は、38 字 ぜんぶを 画面に 書く (0 で 止まらない) ので、長さを 変えない
#  - 画面の 上の 「Level:」は、プログラムが 1 字ずつ 書く (lda #字 / jsr vram_put が 6 回)。その 字を 「  レベル:」に かえる
#  - はじめの 画面は neslib の RLE。「Created With」の 12 ますだけ 同じ 長さで 書きかえる
#  - 「Ludum Dare #50 (04/22)」「Copyright 2022」と、道具の 名前 「NES Puzzle Maker / https://puzzle.nes.science」は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'felineflood.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'felineflood_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '88855f15d87d8a48e8f11fa81f1fa7bd', '元の ROM が ちがう'
P, C = 16, 16 + 0x8000
off = lambda a: a - 0x8000 + P
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- 元の ROM の 場所 ----------
TITLE, INTRO, ENDING = 0x9146, 0x9546, 0x9946          # 名前表 (各 $400)
assert d[off(TITLE) - 0x1050:off(TITLE) - 0x103e] == b'PATCH TARGET 1.00\0'
STR = {                                                 # put_str の 文字列 (アドレス: 元の 文字)
    0xb3af: b'Thank you for playing!',
    0xb3c6: b'Your time:       ',
    0xb3d8: b'Congratulations!',
    0xb3e9: b'You escaped! ',
    0x9d60: b'Cats saved:        ',
    0xe4ef: b'Retry level',
    0xe4fb: b'- Paused -',
    0xe506: b'Continue',
    0x8108: b'Feline Flood Fiasco (aaa)   ',
    0xd62b: b'Stuck? Press start (enter) to   reset.',   # うごけない とき 上に 出る。38 字 ぜんぶ 書かれる (0 で 止まらない)
}
for a, s in STR.items(): assert d[off(a):off(a) + len(s) + 1] == s + b'\0', hex(a)

# ---------- 日本語 ----------
TR_STR = {
    0xb3af: '   あそんで くれて ありがとう!',   # 行 20 (左から 5)
    0xb3c6: 'かかった じかん:',               # 行 24。うしろに 時間 (列 22)。長さは 17 に そろえる
    0xb3d8: '     おめでとう!',               # 行 5 (列 8)
    0xb3e9: ' だっしゅつ せいこう!',            # 行 8 (列 9)
    0x9d60: 'たすけた ねこ:',                  # 行 22。数は 列 20 に 別に 書く。長さは 19 に そろえる
    0xe4ef: 'やりなおす',
    0xe4fb: ' - ポーズ -',
    0xe506: 'つづける',
    0x8108: 'ネコホテル おおみず そうどう!',          # ゲームの 名前 (28 字)。題と 同じに
    0xd62b: 'うごけない? スタートで さいしょから'.ljust(32) + 'やりなおせる',   # 32 字で 次の 行 (6 字)。38 字 ちょうど
}
PAD = {0xb3c6, 0x9d60, 0xd62b, 0x8108}                                   # 元と 同じ 長さに 空白で うめる もの
# 名前表: (画面, 行): (元の 字, 日本語, 寄せ)。元の 字を 消して、'l' は 同じ 所から、'c' は 同じ まん中に 書く
TR_NAM = {
    (INTRO, 6): ('How To Play', 'あそびかた', 'l'),
    (INTRO, 10): ('Save the cats!', 'ねこを たすけよう!', 'c'),
    (INTRO, 16): ('Delay flowing water', 'みずの ながれを おくらせよう', 'c'),
    (INTRO, 22): ('Get to the exit alive!', 'ぶじに でぐちへ いこう!', 'c'),
    (ENDING, 4): ('- You Escaped! -', '- だっしゅつ せいこう! -', 'c'),
    (ENDING, 7): ('You managed to safely', 'ねこを ぜんぶ つれて、', 'l'),
    (ENDING, 8): ('escape the flooded', 'みずびたしの ホテルから', 'l'),
    (ENDING, 9): ('building with all of the', 'ぶじに にげだしました。', 'l'),
    (ENDING, 10): ('cats,with seconds to', 'あと すこしで', 'l'),
    (ENDING, 11): ('spare.', 'まにあわない ところでした!', 'l'),
    (ENDING, 14): ('- Congratulations! -', '- おめでとう! -', 'c'),
    (ENDING, 26): ('Thank you for playing!', 'あそんで くれて ありがとう!', 'c'),
    (TITLE, 7): ('Feline Flood Fiasco!', 'ネコホテル おおみず そうどう!', 'c'),
    (TITLE, 27): ('', 'にほんごばん (ひこうしき)', 'c'),          # 空いた 行に 足す
}

# ---------- タイル ----------
# 日本語に したあとも 画面に 出る 英語 (この 字の タイルは さわらない)
KEEP = ['Ludum Dare #50 (04/22)', 'Copyright 2022',
        'NES Puzzle Maker', 'https://puzzle.nes.science',
        '0123456789/:', 'n/a', ' -!()?']
used = set(''.join(KEEP))
d[C + 0x1000:C + 0x2000] = d[C:C + 0x1000]                         # 背景用の 写し
assert d[off(0x8096):off(0x809d)] == bytes([0xa9, 0x80, 0x85, 0x1a, 0x8d, 0x00, 0x20]); d[off(0x8097)] = 0x90   # 背景 = パターン表 1
FREE = [t for t in range(0x40, 0x80) if t != 0x60]                 # 主人公の 絵の 所。$60 は put_str の 文字列で 0 (おわり) に なる
FREE += [0x60 + c for c in range(0x21, 0x7f) if chr(c) not in used]   # $DF (⌂) は 使わない
# ほかに、CHR で 空で、どの 画面・スプライトにも 出ない タイル (元の ROM で 20 面 ぜんぶと メニューを 動かして 確かめた)
EMPTY = [0xeb, 0xec, 0xed, 0xee, 0xef, 0xf2, 0xf3, 0xfc, 0xfd, 0xfe]
assert not any(any(d[C + t * 16:C + t * 16 + 16]) for t in EMPTY)
FREE += EMPTY
TILES = {}
def tile(ch):
    if ch in used: return 0x60 + ord(ch)
    if ch not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[ch] = t; g = bytes(FONT[ch]); a = C + 0x1000 + t * 16
        d[a:a + 8] = g; d[a + 8:a + 16] = g                       # 色 3 (元の ASCII と 同じ)
    return TILES[ch]
enc = lambda s: bytes(tile(c) for c in s)

for a, s in TR_STR.items():
    n = len(STR[a]); t = enc(s)
    if a in PAD: t += bytes([0x80]) * (n - len(t))
    if a == 0xd62b: assert len(t) == n
    assert len(t) <= n, (hex(a), s)
    t = bytes((x - 0x60) & 255 for x in t)                                   # put_str は 文字コード + $60 を 書く
    assert 0 not in t
    d[off(a):off(a) + n + 1] = t + b'\0' * (n + 1 - len(t))

for (scr, r), (o, s, al) in TR_NAM.items():
    row = off(scr) + r * 32
    line = d[row:row + 32]
    ob = bytes(ord(c) + 0x60 for c in o)
    if o:
        c0 = line.find(ob); assert c0 >= 0 and line.find(ob, c0 + 1) < 0, (hex(scr), r, o)
    else:
        c0 = 16
    line[c0:c0 + len(ob)] = bytes([0x80]) * len(ob)
    t = enc(s)
    x = c0 if al == 'l' else c0 + (len(ob) - len(t)) // 2
    assert 1 <= x and x + len(t) <= 31 and set(line[x:x + len(t)]) <= {0x80}, (s, x)   # 空いた 所 だけに 書く
    line[x:x + len(t)] = t
    d[row:row + 32] = line

# ---------- はじめの 画面 「Created With」 (同じ 12 ます) ----------
ob = bytes(ord(c) + 0x60 for c in 'Created With'); assert d[P:C].count(ob) == 1
a = d.index(ob, P); t = enc('   使ったツール:'); t += bytes([0x80]) * (len(ob) - len(t)); assert len(t) == len(ob) and 0 not in t; d[a:a + len(ob)] = t

# ---------- 画面の 上の 「Level:」 (lda #字 / jsr vram_put) ----------
LEVEL = 0xd6b8
for i, (o, n) in enumerate(zip('Level:', '  レベル:')):
    a = off(LEVEL) + i * 5; assert d[a:a + 3] == bytes([0xa9, ord(o) + 0x60, 0x20]); d[a + 1] = tile(n)

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(FREE)))
