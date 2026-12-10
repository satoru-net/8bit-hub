# Through Dimensions (IGW Games / Sarah Parker、MIT) の 画面の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM と、元の ソースの 画面データ (graphics/*.nam・*.h) だけを 読む。
# 作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 throughdim_ja.py [out.nes]
#
# しくみ
#  - 画面 (題・おはなし・まくあいの 文・おわり・クレジット) は .nam を RLE (neslib の 形) で ROM に 入れて ある。
#    元の .h と 同じ バイト列を ROM で さがし、文字を かえた .nam を 同じ 形で 圧縮しなおして、元の 場所に 入れる
#    (元より 長く なる ときは とまる。下の 2 つは 別の 場所に 置く)
#  - かなの 字形 (美咲フォント 8x8、kana8.json) は、その 画面が 使う CHR バンクの 空いた タイル ($60〜) に 置く。
#    英数字は ゲームの 字 (文字コード - $20) を そのまま 使う
#  - 「- Paused -」は put_str (文字コード - $20 が タイル) なので、かなの タイル番号 + $20 を 書く
#  - 題の 画面の 行 6 (空いて いる) に 「にほんごばん (ひこうしき)」を 足す。圧縮すると 元より 16 バイト 長く なるので、
#    題の 画面の データだけ 固定バンクの 空き ($F870〜) に 置き、title.c の 「lda #<title / ldx #>title」の 2 バイトを 書きかえる
#  - 「さけめの おく」の 画面 (screen_whereends) も 空きに 置き、LEVEL_INTRO_SCREEN の 表の 2 バイトを 書きかえる。
#    元の ゲームの 音の ドライバ (FamiTone) が、クリアの 画面に うつる ときに この 画面の データ ($F345〜) を
#    音の データとして 読んで しまう ので、元の バイトを そのまま のこして 音も 元と 同じに する
#  - クレジットの 「@IGW Games」「2021 @IGWGames」「For Ludum Dare 48」、題名の 「Through Dimensions」は そのまま
import sys, os, json, re, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'original')
ROM = os.path.join(SRC, 'throughdim.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'throughdim_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '9f4f86de1ed667da37a108f791f29a5f', '元の ROM が ちがう (作者が 2026-12-10 に 送って くれた 版を 使う)'
P, C = 16, 16 + 0x40000                       # MMC1: PRG 256K、CHR 128K (4K の バンク × 32)
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

class Bank:
    def __init__(s, bank, free):
        s.bank = bank; s.base = C + bank * 4096; s.map = {}
        s.free = [t for t in free if not any(d[s.base + t * 16:s.base + t * 16 + 16])]
        a = s.base + 0x21 * 16; s.planes = (any(d[a:a + 8]), any(d[a + 8:a + 16]))   # 「A」と 同じ 色で 描く
    def tile(s, c):
        if c in s.map: return s.map[c]
        if 0x20 <= ord(c) < 0x80: return ord(c) - 0x20
        if not s.free: raise SystemExit('バンク %x の 空きタイルが 足りません' % s.bank)
        t = s.free.pop(0); s.map[c] = t; g = FONT[c]; a = s.base + t * 16
        for y in range(8):
            if s.planes[0]: d[a + y] = g[y]
            if s.planes[1]: d[a + 8 + y] = g[y]
        return t
    def enc(s, text): return bytes(s.tile(c) for c in text)
BM = Bank(0, range(0x60, 0xe0))               # メニューや 文の 画面
BT = Bank(0xa, range(0x60, 0xa0))             # 題・おわりの 画面

def rle(b):                                   # neslib の vram_unrle の 形
    tag = 0
    while tag in b: tag += 1
    out = [tag]; last = None; n = 0
    for x in b:
        if x != last or n == 255:
            if n > 1: out += [tag, n]; n = 0
            elif n == 1: out.append(last); n = 0
            out.append(x); last = x
        else: n += 1
    if n > 0: out += [tag, n]
    return bytes(out + [tag, 0])

S = {}
FREE = 0xf870                                  # 固定バンクの 空き (元は $F865〜$FBFF が 0)
assert not any(d[P + 0x3c000 + 0x3865:P + 0x3c000 + 0x3c00])
def screen(name, bank, rows, move=None):
    # move: None = 元の 場所に 入れる / 'code' = 新しい 場所に 置き 「lda #<画面 / ldx #>画面」を むけなおす /
    #       ('table', n) = 新しい 場所に 置き LEVEL_INTRO_SCREEN の n ばんめ ($F81A〜、RAM に 写す 元の 表) を むけなおす
    global FREE
    nam = bytearray(open(os.path.join(SRC, 'graphics', name + '.nam'), 'rb').read())
    ob = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-fA-F]{2})', open(os.path.join(SRC, 'graphics', name + '.h')).read()))
    i = d.find(ob, P, C); assert i >= 0 and d.find(ob, i + 1, C) < 0, name
    for (r, c0, c1), (text, align) in rows.items():   # c0..c1: 元の 文字が ある 列 (ここを 消して 書く)
        w = c1 - c0 + 1; assert len(text) <= w, (name, r, text, w)
        assert all(x < 0x60 for x in nam[r * 32 + c0:r * 32 + c1 + 1]), (name, r)
        t = bank.enc(text); k = w - len(t); l = {'l': 0, 'c': k // 2, 'r': k}[align]
        nam[r * 32 + c0:r * 32 + c1 + 1] = bytes(l) + t + bytes(k - l)
    nb = rle(nam)
    if move is None:
        assert len(nb) <= len(ob), (name, len(nb), len(ob))
        d[i:i + len(ob)] = nb + bytes(len(ob) - len(nb))
    else:                                      # 元の データは さわらずに のこす
        a = 0xc000 + (i - P) % 0x4000; assert i - P >= 0x3c000, name
        if move == 'code':
            ref = bytes([0xa9, a & 255, 0xa2, a >> 8]); r = d.find(ref, P, C); assert r >= 0 and d.find(ref, r + 1, C) < 0, name
            at = (r + 1, r + 3)
        else:
            r = P + 0x3c000 + (0xf81a - 0xc000) + 2 * move[1]; assert d[r:r + 2] == bytes([a & 255, a >> 8]), name
            at = (r, r + 1)
        o = FREE - 0xc000 + 0x3c000 + P; assert FREE + len(nb) <= 0xfc00 and not any(d[o:o + len(nb)])
        d[o:o + len(nb)] = nb; d[at[0]] = FREE & 255; d[at[1]] = FREE >> 8; FREE += len(nb)
    S[name] = (nam, bank.bank)
def box(name, bank, lines, c0=4, c1=27):
    screen(name, bank, {(r, c0, c1): (t, 'c') for r, t in lines.items()})

screen('title', BT, {(9, 4, 27): ("- スタートで はじめる -", 'c'), (6, 4, 27): ("にほんごばん (ひこうしき)", 'c')}, 'code')
box('badend', BT, {8: "クリア"}, 9, 21)
box('goodend', BT, {3: "ぶじに いえに", 4: "かえれました!", 7: "いえが みえます。", 8: "なにもかも おぼえて", 9: "いる とおりです。",
                    12: "なにが おきたのかは", 13: "わからない ままでも いい。", 16: "もう あんしん です。"}, 3, 28)
screen('intro', BM, {(2, 2, 8): (" おはなし", 'l'), (4, 2, 28): (" あるひ にわの ていれを して", 'l'), (5, 2, 28): (" いると ふしぎな くもが", 'l'),
                     (6, 2, 28): (" ありました。「なんだろう?」", 'l'), (7, 2, 28): (" この くもが じんせいを", 'l'), (8, 2, 28): (" かえるとは しりません でした。", 'l'),
                     (16, 2, 11): (" そうさ", 'l'), (19, 2, 28): (" じゅうじキー      うごく", 'l'), (20, 2, 28): (" スタート        ポーズ", 'l'),
                     (21, 2, 28): (" A ボタン        しらべる", 'l')})
box('screen_firstlev', BM, {10: "いま なにが おきたの?", 12: "それに あの ふしぎな", 13: "くもは なんだろう?"})
box('screen_gems', BM, {10: "この ほうせきは なに?", 12: "だいじな もの みたい。", 14: "あとで ぜんぶ ひつように", 15: "なる きが する!"})
box('screen_secondlev', BM, {10: "じかんを たびして いるの?", 11: "", 13: "それとも くうかん?", 15: "ほかの なにか?"})
box('screen_gohome', BM, {10: "どんどん ふかい さけめに", 11: "おちて いく みたい。", 12: "", 14: "もう いえに", 15: "かえりたい。"})
screen('screen_whereends', BM, {(r, 4, 27): (t, 'c') for r, t in {10: "さけめの おくへ すすむ", 11: "うちに ふと おもう。", 12: "", 14: "これは どこで", 15: "おわるの だろう?"}.items()}, ('table', 10))
box('game_over', BM, {10: "まえにも ここに", 11: "きた きが する。", 13: "きっと わるい", 14: "ゆめ だったんだ。"})
box('credits', BM, {10: "48 じかんで つくった ひと", 16: "あそんで くれて ありがとう!"})   # 行 11 「@IGW Games」と 行 13 は そのまま

# 一時停止の 文字 (put_str は 文字コード - $20 を タイルに する)
i = d.find(b'- Paused -', P, C); assert i >= 0 and d.find(b'- Paused -', i + 1, C) < 0
t = bytes(x + 0x20 for x in BM.enc("- ポーズちゅう -")); assert len(t) == 10 and 0 not in t; d[i:i + 10] = t

# 画面の 下の 「Gems」「Layer」 (2026-12-10)。字の タイルは 2 つの ことばで 「e」を 共有して いるので、
# 共有する 場所が 同じに なる 「ほうせき」「かいそう」に して、字形だけを 入れかえる (プログラムは そのまま)。
# 同じ 字の タイルが ある バンク (遊ぶ 画面の バンク すべて) を 書きかえる。字は 色 1、地は 色 3
# 2026-12-10 ユーザーの 希望で 「かいそう」→「レイヤー」。「Layer」の 4 字目 (e の タイル $EE) は 「ー」に なるので、
# 「Gems」の 2 字目だけ 使って いない タイル $EA (もとは 消された 「Player」の P) に かえる (lda #$EE → lda #$EA の 1 バイト)
i = d.find(bytes([0xa9, 0xe2, 0x20]), P, C)
m = [k for k in range(P, C - 11) if d[k] == 0xa9 and d[k + 1] == 0xe2 and d[k + 2] == 0x20 and d[k + 5] == 0xa9 and d[k + 6] == 0xee and d[k + 7] == 0x20 and d[k + 10] == 0xa9 and d[k + 11] == 0xe3]
assert len(m) == 1, m
d[m[0] + 6] = 0xea
HUD = {0xe2: 'ほ', 0xea: 'う', 0xe3: 'せ', 0xf1: 'き', 0xf3: 'レ', 0xec: 'イ', 0xed: 'ヤ', 0xee: 'ー', 0xef: ' '}
ref = {t: bytes(d[C + 4 * 4096 + t * 16:C + 4 * 4096 + t * 16 + 16]) for t in HUD}
nb = 0
for bank in range(32):
    b = C + bank * 4096
    if not all(d[b + t * 16:b + t * 16 + 16] == r for t, r in ref.items()): continue
    nb += 1
    for t, c in HUD.items():
        g = FONT[c] if c != ' ' else [0] * 8
        for y in range(8): d[b + t * 16 + y] = 0xff; d[b + t * 16 + 8 + y] = 0xff ^ g[y]
assert nb >= 20, nb

open(OUT, 'wb').write(d)
print('メニューの バンク: かな %d 字 / 題の バンク: かな %d 字' % (len(BM.map), len(BT.map)))

if os.environ.get('TD_PREVIEW'):              # 確かめ用: 書きかえた 画面を 並べた 絵
    from PIL import Image
    names = list(S); im = Image.new('L', (4 * 260, ((len(names) + 3) // 4) * 244), 60)
    for n, k in enumerate(names):
        nam, b = S[k]; c = d[C + b * 4096:C + (b + 1) * 4096]
        for i2, t in enumerate(nam[:960]):
            for y in range(8):
                a = c[t * 16 + y]; bb = c[t * 16 + 8 + y]
                for x in range(8):
                    im.putpixel(((n % 4) * 260 + (i2 % 32) * 8 + x, (n // 4) * 244 + (i2 // 32) * 8 + y), (0, 90, 170, 255)[((a >> (7 - x)) & 1) | (((bb >> (7 - x)) & 1) << 1)])
    im.save(os.environ['TD_PREVIEW'])
