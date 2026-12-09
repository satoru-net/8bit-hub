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
#  - かなの 字形 (美咲フォント 8x8) は、日本語に したあと どこにも 使われない ASCII の タイル
#    (大文字 B・G・H など、記号) と、CHR で 空の タイル ($EB〜) に 描きなおす。元の 字と 同じ 色 3 (面 0 と 1)
#  - うごけない ときに 上に 出る 「Stuck? ...」は、38 字 ぜんぶを 画面に 書く (0 で 止まらない) ので、長さを 変えない
#  - 「Feline Flood Fiasco!」 (題)、「Ludum Dare #50 (04/22)」「Copyright 2022」、
#    はじめの 「Created With NES Puzzle Maker / https://puzzle.nes.science」 (道具の 名前)、
#    画面の 上の 「Level:」 は そのまま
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
    0xd62b: 'うごけない? ポーズで やりなおし',   # 行の 列 2〜31 (30 字) の あと 列 0・1、次の 行の 列 2〜7
}
PAD = {0xb3c6, 0x9d60, 0xd62b}                                   # 元と 同じ 長さに 空白で うめる もの
# 名前表: (画面, 行): (元の 字, 日本語, 寄せ)。元の 字を 消して、'l' は 同じ 所から、'c' は 同じ まん中に 書く
TR_NAM = {
    (INTRO, 6): ('How To Play', 'あそびかた', 'l'),
    (INTRO, 10): ('Save the cats!', 'ねこを たすけよう!', 'c'),
    (INTRO, 16): ('Delay flowing water', 'みずの ながれを おくらせよう', 'c'),
    (INTRO, 22): ('Get to the exit alive!', 'ぶじに そとに でよう!', 'c'),
    (ENDING, 4): ('- You Escaped! -', '- だっしゅつ せいこう! -', 'c'),
    (ENDING, 7): ('You managed to safely', 'ねこを みんな つれて', 'l'),
    (ENDING, 8): ('escape the flooded', 'みずびたしの たてものから', 'l'),
    (ENDING, 9): ('building with all of the', 'ぶじに でられたよ!', 'l'),
    (ENDING, 10): ('cats,with seconds to', 'ほんとうに ぎりぎり', 'l'),
    (ENDING, 11): ('spare.', 'だったね!', 'l'),
    (ENDING, 14): ('- Congratulations! -', '- おめでとう! -', 'c'),
    (ENDING, 26): ('Thank you for playing!', 'あそんで くれて ありがとう!', 'c'),
    (TITLE, 27): ('', 'にほんごばん (ひこうしき)', 'c'),          # 空いた 行に 足す
}

# ---------- タイル ----------
# 日本語に したあとも 画面に 出る 英語 (この 字の タイルは さわらない)
KEEP = ['Feline Flood Fiasco!', 'Ludum Dare #50 (04/22)', 'Copyright 2022',
        'Created With', 'NES Puzzle Maker', 'https://puzzle.nes.science',
        'Feline Flood Fiasco (aaa)', 'Level:', '0123456789/:', 'n/a', ' -!()?']
used = set(''.join(KEEP))
FREE = [0x60 + c for c in range(0x21, 0x7f) if chr(c) not in used]   # $DF (⌂) は 使わない
# ほかに、CHR で 空で、どの 画面・スプライトにも 出ない タイル (元の ROM で 20 面 ぜんぶと メニューを 動かして 確かめた)
EMPTY = [0xeb, 0xec, 0xed, 0xee, 0xef, 0xf2, 0xf3, 0xfc, 0xfd, 0xfe, 0x6e, 0x6f, 0x7e, 0x7f]
assert not any(any(d[C + t * 16:C + t * 16 + 16]) for t in EMPTY)
FREE += EMPTY
TILES = {}
def tile(ch):
    if ch in used: return 0x60 + ord(ch)
    if ch not in TILES:
        assert FREE, 'タイルが 足りない'
        t = FREE.pop(0); TILES[ch] = t; g = bytes(FONT[ch]); a = C + t * 16
        d[a:a + 8] = g; d[a + 8:a + 16] = g                       # 色 3 (元の ASCII と 同じ)
    return TILES[ch]
enc = lambda s: bytes(tile(c) for c in s)

for a, s in TR_STR.items():
    n = len(STR[a]); t = enc(s)
    if a in PAD: t += bytes([0x80]) * (n - len(t))
    if a == 0xd62b: assert len(t) == n
    assert len(t) <= n, (hex(a), s)
    t = bytes(x - 0x60 for x in t)                                   # put_str は 文字コード + $60 を 書く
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

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(FREE)))
