# Closing In: Barney's Daring Escape (IGW Games (Sarah Parker)、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 daringescape_ja.py [out.nes]
#
# しくみ (nes-starter-kit の エンジン。MMC1、PRG 16K x16、CHR 4K x32)
#  - 文字は 「文字コード - 0x20」 が タイル番号 (put_str も 会話の 窓も おなじ)。
#    CHR の バンク 0 (メニュー用、graphics/ascii.chr) の タイル $60〜$DF は 空いて いて どこでも 使って いない。
#    そこに かなを 描き、文字コード $80〜$FF で 書く (0 が 出ないので 文字列の おわりと まざらない)
#  - 文字列は PRG バンク 2 に ある。元の 場所に 上書きし、入らない ときは バンク 2 の 空き ($BE20〜、0 で うまって いる) に 置いて、
#    呼ぶ 側の 「lda #<s / ldy #0 / sta (sp),y / iny / lda #>s」 の アドレスを 書きかえる
#  - 会話は 1 行 30 字 x 3 行 で 1 ページ (game_text.c)。行を 30 字に うめて ならべる。元の 長さ 以下に して 元の 場所に 置く
#  - 題の 画面: 「Press Start」 を 書く jsr put_str を、バンク 2 の 空きの 小さな 手続きに 向けて、
#    put_str の あとに もう 1 回 put_str で 「にほんごばん (ひこうしき)」 を 行 21 に 書く (画面を 止めて いる あいだ)
#  - ロゴ (題名)・Copyright・@igwgames・「Made in 48hrs for #LDJAM 42」・Game Over・
#    つかった 道具の 名前・URL は そのまま。こわれた ときの エラー画面 (開発用) も そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'daringescape.nes')
ARGS = [x for x in sys.argv[1:] if not x.startswith('--')]
OUT = ARGS[0] if ARGS else 'daringescape_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'db66ba50a468adca8955ec41555c81c2', '元の ROM が ちがう'
P = 16; C = 16 + 16 * 0x4000
B2 = P + 2 * 0x4000                         # PRG バンク 2 ($8000〜)
off = lambda a: B2 + (a - 0x8000)
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
PUT_STR, DECSP4 = 0xe8bc, 0xeabb

# ---------- かなの タイル (CHR バンク 0 の $60〜$DF) ----------
FREE_T = list(range(0x60, 0xe0))
assert not any(d[C + 0x60 * 16:C + 0xe0 * 16])
TILES = {}
def tile(c):
    if 0x20 <= ord(c) < 0x7f: return ord(c) - 0x20
    if c not in TILES:
        assert FREE_T, 'タイルが 足りない'
        t = FREE_T.pop(0); TILES[c] = t; a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(FONT[c])     # 元の 字と おなじ 色 3
    return TILES[c]
def enc(s): return bytes(tile(c) + 0x20 for c in s)

# ---------- バンク 2 の 空き ----------
FREE0, FREE1 = 0xbe20, 0xbfe0
assert not any(d[off(FREE0):off(FREE1)])
free = [FREE0]
def alloc(b):
    a = free[0]; assert a + len(b) <= FREE1, 'バンク 2 の 空きが 足りない'
    d[off(a):off(a) + len(b)] = b; free[0] += len(b); return a

def strlen(a):
    n = 0
    while d[off(a) + n]: n += 1
    return n
def repoint(old, new):
    pat = bytes([0xa9, old & 255, 0xa0, 0x00, 0x91, 0xdc, 0xc8, 0xa9, old >> 8])
    i = d.find(pat, B2, B2 + 0x4000); assert i >= 0 and d.find(pat, i + 1, B2 + 0x4000) < 0, hex(old)
    d[i + 1] = new & 255; d[i + 8] = new >> 8

# ---------- 1. 画面の 文字 (put_str) ----------
TABLE = []
def put(a, eng, ja, pad=''):
    """a: 元の 文字列。pad='c' なら 元の 長さの 中で まん中に よせる"""
    n = strlen(a); assert bytes(d[off(a):off(a) + n]).decode() == eng, (hex(a), eng)
    if pad == 'c' and len(ja) < n: ja = ' ' * ((n - len(ja)) // 2) + ja
    b = enc(ja)
    if len(b) <= n: d[off(a):off(a) + n + 1] = b + bytes(n + 1 - len(b))
    else: repoint(a, alloc(b + b'\0'))
    if eng.strip(): TABLE.append((eng, ja.strip()))

put(0xbcf5, 'Press Start', 'スタートで はじめる', 'c')
put(0xa0b7, '- Paused -', '- ポーズちゅう -')
put(0x8cb1, 'Continue?', 'つづける?')
put(0x8cbb, 'Yes', 'はい')
put(0x8cbf, 'No', 'いいえ')
put(0x8cc2, 'Daydream', 'ゆめ', 'c')
put(0x8ccb, 'Barney realized he had', 'バーニーは たびの とちゅうで')
put(0x8ce2, 'dreampt about dying at', 'やられて しまう ゆめを')
put(0x8cf9, 'this point in his ', 'みて いた ことに')
put(0x8d0c, 'journey...', 'きづいた...')
put(0x8d17, 'He wakes to find the', 'めを さますと せかいは')
put(0x8d2c, 'world still shrinking,', 'まだ ちぢみ つづけ、')
put(0x8d43, 'and his health', 'からだも よわって')
put(0x8d52, 'deteriorating.', 'いた。')
put(0x8d61, 'RUN, BARNEY!!', 'にげろ、バーニー!!', 'c')
# クリアの 画面
put(0x8376, '- Congratulations -', '- おめでとう -', 'c')
put(0x838a, 'With your help, Barney', 'きみの おかげで バーニーは')
put(0x83a1, 'was able to find his way', 'あんぜんな じげんに')
put(0x83ba, 'to a safe dimension.', 'たどりつけた。')
put(0x83cf, 'Since you found enough', 'ぶひんが たくさん あつまったので')
put(0x83e6, 'vacuum pieces, the', 'この じげんの かがくしゃが')
put(0x83f9, 'the scientists in this', 'こわれた せかいを')
put(0x8410, 'dimension were able to', 'もとに もどせた。')
put(0x8427, 'reverse the damage.', '')
put(0x843b, 'Barney is headed back', 'バーニーは いえに')
put(0x8451, 'home.', 'かえる ところだ。')
put(0x8457, 'The scientists in this', 'この じげんの かがくしゃは')
put(0x846e, 'dimension were able to', 'こわれるのを とめられたが、')
put(0x8485, 'stop the damage, though', 'もとには もどせなかった。')
put(0x849d, 'they could not reverse', '')
put(0x84b4, 'it.', '')
put(0x84b8, 'Barney has been', 'バーニーは かがくしゃたちと')
put(0x84c8, 'welcomed to stay with', 'この じげんで くらす')
put(0x84de, 'the scientists in their', 'ことに なった。')
put(0x84f6, 'dimension.', '')
# クレジット
put(0x8501, '- Credits -', '- クレジット -', 'c')
put(0x850d, 'Game Design and Logic', 'ゲームデザイン・プログラム')
put(0x8523, 'Created using:', 'つかった どうぐ:')
put(0x85da, 'NES Starter Kit is a free', 'NES Starter Kit は ファミコンの')
put(0x85f4, 'game + guide for making', 'ゲームの つくりかたを まなべる')
put(0x860c, 'Nintendo Games.', 'むりょうの ゲームと ガイド。')
put(0x861c, 'If I could make this in', '48 じかんで これが つくれた。')
put(0x8634, '48 hours, what could', '  きみなら なにが')
put(0x8649, 'you do?', 'つくれるかな?')
put(0x8675, 'Thanks for', 'あそんで くれて')
put(0x8680, ' Playing!', ' ありがとう!')

# ---------- 2. 会話 (1 行 30 字、3 行で 1 ページ) ----------
PTRS = P + 15 * 0x4000 + (0xb09e - 0x8000)   # 固定バンクの 会話ポインタ (introductionText〜leveCompleteText)
def talk(a, eng_head, pages):
    n = strlen(a); assert bytes(d[off(a):off(a) + len(eng_head)]).decode() == eng_head, hex(a)
    rows = []
    for pg in pages:
        assert len(pg) <= 3, pg
        rows += list(pg) + [''] * (3 - len(pg))
    while rows[-1] == '': rows.pop()
    for r in rows: assert len(r) <= 30, r
    s = ''.join(r.ljust(30) for r in rows[:-1]) + rows[-1]
    b = enc(s); assert len(b) <= n, (eng_head, len(b), n)
    d[off(a):off(a) + n + 1] = b + bytes(n + 1 - len(b))
    TABLE.append((eng_head + '…', ' / '.join(' '.join(x for x in pg if x) for pg in pages)))

INTRO = [
    ['こんにちは! げんき?'],
    ['...まって、なんで にげないの!?', 'せかいが おわろうと してるよ!'],
    ['せかいが なぞの ちからに', 'のみこまれて いるんだ。'],
    ['すむ ばしょが なくなって いく!', 'どこかに にげみちが ある はず!'],
    ['わし? もう はしれないよ。', 'いいんだ。 いい じんせい だった...'],
    ['いけ! まだ まにあう うちに!'],
]
SAME4 = [   # allVacuums と notAllVacuums の はじめの 4 ページ
    ['まあ たいへん、だいじょうぶ!?', 'その みちから きた ひとは', 'なんびゃくねんも いなかったわ。'],
    ['あそこには しっぱいした', 'ロボットを おいて いるの。', 'ずっと むかし だれかが'],
    ['まちがえて、おとなしい', 'はたらく ロボットが', 'とても らんぼうに なったの。'],
    ['あなたの せかいが きえて、', 'すむ ばしょが なくなって', 'いるのね?'],
]
talk(0xa122, 'Welcome to nes', [['nes-starter-kit へ ようこそ!']])
talk(0xa13e, 'Hello! How', INTRO)
talk(0xa319, 'It never ends', [
    ['きりが ない! なんにちも', 'くらやみから にげて きた。'],
    ['20 の じげんを とおりぬけた のに', 'まだ おわりが みえない!'],
    ['もう はしれない。 くらやみが', 'あしの いたみを けして', 'くれると いいな...'],
])
talk(0xa419, 'The thing next', [['となりに あるのは ハートだよ。', 'たいりょくが すこし もどる。', 'とって いきな!']])
talk(0xa473, 'Grab the key', [['みなみに ある カギを とって!', '', 'やくに たつ かも...']])
talk(0xa4c9, 'The weird thing', [
    ['となりの へんな ものは、', 'くうかんを ととのえる きかいの', 'ぶひんだよ。'],
    ['くみたてる ことが できれば、', 'ぜんぶ もとに もどせる', 'かもしれない...'],
    ['でも しってる ぶひんは これだけ。', 'ちいさな さけめを なおすにも', 'たくさん いるんだ。'],
    ['まだ にげるなら、これを', 'あつめて おくと いい。'],
    ['だれかが つかって、なんとか', 'して くれるかも!'],
])
talk(0xa662, 'Some creatures', [
    ['せかいが ちぢむのを みて、', 'おかしく なった いきものが', 'いるんだ...'],
    ['あいつらは おそって くるよ。', 'よけないと やられるよ!'],
    ['なぜか わしは へいき だけど、', 'たびびとが たくさん', 'やられるのを みた。'],
    ['きを つけて!'],
])
talk(0xa77c, 'RUN!!!!', [['にげろ!!!!']])
talk(0xa784, 'The darkness', [['くらやみが もっと はやく', 'せまって きた。 いそいで!']])
talk(0xa7c8, "I've heard", [
    ['この さきに かがくしゃの', 'けんきゅうじょが あるらしい。', 'ロボットと いきものを'],
    ['あわせて いるって うわさだ。'],
    ['じかんと くうかんを', 'あやつれる とも いわれてる。'],
    ['くらやみを とめられる', 'かもしれない。'],
    ['でも つくった ものは', 'らんぼうらしい。 きを つけて!'],
])
talk(0xa96c, 'Hey, you put', [['べつの がめんに うつされた!', 'すごい!']])
talk(0xa998, 'Our lab is', [['けんきゅうじょは このさき! にげろ!']])
talk(0xa9b7, 'Oh my goodness', SAME4 + [
    ['それなら たすけられるわ。', 'なんじゅうねんか まえに おなじ', 'ことが あって、とめかたを みつけたの。'],
    ['くうかんを ととのえる きかいの', 'ぶひんを 12 こも もってるのね。'],
    ['それを くれれば、もとに もどして', 'あなたは いえに かえれるわ。'],
    ['したの とびらから じぶんの', 'じげんに かえれるわ。'],
])
talk(0xac74, 'Oh my goodness', SAME4 + [
    ['ざんねん だけど、あまり', 'できる ことが ないの。', 'まえにも あった けれど...'],
    ['なおすには きかいの ぶひんが', 'いるけど、この じげんには', 'もう ないの。'],
    ['ここで くらしても いいのよ。', 'うしろの とびらの さきが', 'わたしたちの すむ ところ。'],
    ['たべものも ばしょも たっぷり', 'あるわ。', 'ほんとうに おきのどくに...'],
])
talk(0xaf42, 'Barney moved', [['バーニーは つぎの じげんへ', 'すすんだ...']])

# ---------- 3. 題の 画面に 「にほんごばん (ひこうしき)」 ----------
S = 'にほんごばん (ひこうしき)'
ADDR = 0x2000 + 21 * 32 + (32 - len(S)) // 2
sa = alloc(enc(S) + b'\0')
def jsr(a): return bytes([0x20, a & 255, a >> 8])
hook = (jsr(PUT_STR) + jsr(DECSP4) +
        bytes([0xa9, ADDR & 255, 0xa0, 0x02, 0x91, 0xdc, 0xc8, 0xa9, ADDR >> 8, 0x91, 0xdc,
               0xa9, sa & 255, 0xa0, 0x00, 0x91, 0xdc, 0xc8, 0xa9, sa >> 8, 0x91, 0xdc,
               0x4c, PUT_STR & 255, PUT_STR >> 8]))
call = bytes([0xa9, 0xf5, 0xa0, 0x00, 0x91, 0xdc, 0xc8, 0xa9, 0xbc, 0x91, 0xdc]) + jsr(PUT_STR)   # 「Press Start」 を 書く ところ
i = d.find(call, B2, B2 + 0x4000); assert i >= 0 and d.find(call, i + 1, B2 + 0x4000) < 0
ha = alloc(hook)
d[i + 11:i + 14] = jsr(ha)
TABLE.append(('(足した 文)', S))

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル) / バンク 2 の 空き 使った %d バイト' % (len(TILES), len(FREE_T), free[0] - FREE0))
if '--table' in sys.argv:
    for e, j in TABLE: print('| %s | %s |' % (e, j))
