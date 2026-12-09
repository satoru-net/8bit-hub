# Dream Dog Dilemma (IGW Games (Sarah Parker)、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 dreamdog_ja.py [out.nes]   (元の ROM は ../original/dreamdog.nes、md5 で 確かめる)
#
# しくみ
#  - 文字は ぜんぶ CHR バンク 0 (メニュー用 4K、ascii.chr) の タイルで 出る。かなの 字形は この バンクの
#    「どの 画面でも 使わない タイル」($60〜$DF の うち 題の 絵が 使わない もの) に 置く。
#    $E0〜$FF は 使わない (わくの 絵や、こわれた 文字の 演出 ((c + rand) & $7F) で 出る ので)
#  - 会話 (player.c の 文字列) と put_str の 文字は 「文字コード - $20 = タイル」。同じ 場所に 同じ 長さ 以下で 書く
#    (会話は 1 ページ 3 行 × 30 字。行は 30 字に 空白で そろえ、さいごだけ 0 で おわる)
#  - 題・おはなし・おわり・ひかりの ちゅうい の 画面は RLE (vram_unrle) の 名前表。ほどいて 書きかえ、
#    もとの 大きさ 以下に つめなおす
#  - 名前 (Dream Dog Dilemma の ロゴ、Ludum Dare、スタッフ ロールの 画面、HUD の 「Layer」) は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'dreamdog.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'dreamdog_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '023acd1323f8dfa0fd753b2a76d507b6', '元の ROM が ちがう'
P, C = 16, 16 + 8 * 16384                      # MMC1: PRG 128K、CHR 128K (4K バンク × 32)。メニューは CHR バンク 0
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))

# ---------- RLE (neslib の vram_unrle と 同じ 形) ----------
def unrle(b):
    tag = b[0]; out = []; i = 1; last = 0
    while True:
        x = b[i]; i += 1
        if x == tag:
            n = b[i]; i += 1
            if n == 0: return bytearray(out), i
            out += [last] * n
        else: out.append(x); last = x
def rle(b):
    tag = 0
    while tag in b: tag += 1
    out = [tag]; last = None; n = 0
    for x in b:
        if x == last and n < 255: n += 1; continue
        if n > 1: out += [tag, n]
        elif n == 1: out.append(last)
        n = 0; out.append(x); last = x
    if n > 1: out += [tag, n]
    elif n == 1: out.append(last)
    return bytes(out + [tag, 0])
SCREENS = {'title': 0x1f2e8, 'intro': 0x1f164, 'ending': 0x18010, 'epilepsy': 0x1f4ba}   # ファイルの 位置
NAM = {}
for k, a in SCREENS.items():
    nam, n = unrle(d[a:]); assert len(nam) == 1024, k; NAM[k] = (nam, n)

# ---------- かなの タイル ----------
used = set(NAM['title'][0][:960])
FREE = [t for t in range(0x60, 0xe0) if t not in used]  # 題の 絵が 使わない タイル (ほかの 画面・会話は ascii と わくだけ)
for k in ('intro', 'ending', 'epilepsy'): assert all(t < 0x60 or t >= 0xe0 for t in NAM[k][0][:960]), k
TILES = {}
def tile(c):
    if 0x20 <= ord(c) < 0x7f: return ord(c) - 0x20
    if c not in TILES:
        assert FREE, ("タイルが 足りない", c)
        t = FREE.pop(0); TILES[c] = t; a = C + t * 16
        g = bytes(FONT[c]); d[a:a + 8] = g; d[a + 8:a + 16] = g        # ascii と 同じ 色 3 (面 0・1)
    return TILES[c]
def enc(s): return bytes(tile(c) for c in s)
def txt(s): return bytes((t + 0x20) & 255 for t in enc(s))       # 文字コード (タイル + $20)

# ---------- 会話 ----------
W = 30
def wrap(page):
    lines = []
    for part in page.split('/'):
        cur = ''
        for w in part.split(' '):
            if cur and len(cur) + 1 + len(w) > W: lines.append(cur); cur = w
            else: cur = (cur + ' ' + w) if cur else w
        lines.append(cur)
    assert len(lines) <= 3 and all(len(l) <= W for l in lines), page
    return lines
def dialog(at, head, length, pages):
    assert d[at:at + len(head)] == head and d[at + length] == 0 and 0 not in d[at:at + length], hex(at)
    out = b''
    for i, pg in enumerate(pages):
        ls = wrap(pg)
        if i < len(pages) - 1: ls += [''] * (3 - len(ls))
        for j, l in enumerate(ls):
            b = txt(l)
            if not (i == len(pages) - 1 and j == len(ls) - 1): b += txt(' ') * (W - len(l))
            out += b
    assert 0 not in out and len(out) <= length, (hex(at), len(out), length)
    d[at:at + length + 1] = out + bytes(length + 1 - len(out))
    return pages

D = [
 (0x94ef, b'Hello! Be careful', 100, ["こんにちは! きを つけてね。/この せかいは きけん だよ。", "がんばってね!"]),
 (0x95b1, b'Hello! How did', 290, ["こんにちは! どうやって ここに きたの?",
   "そうか。 それなら しかたないね。 いい ことを おしえて あげる。",
   "こういう ドアが あちこちに あるよ。 あけるのに いる かぎの かずが ドアの うえに でて いるんだ。",
   "がんばってね!"]),
 (0x96d4, b'This world is less', 335, ["この せかいは みためより ずっと ふあんてい なんだ! きみを ここに おくった ひとは きみが きらい なんだね...",
   "ぼくは この しまに とじこめられた! あの ちいさな くさが じゃまで でられない!",
   "ちかくの ラジオが とても へん なんだ。 そばで A ボタンを おすと なにか おきるかも。",
   "「A ボタンを おす」って なに? ぼくにも わからない! そう いえって いわれたんだ!"]),
 (0x9824, b'Hi there!', 166, ["やあ! ずっと むかし きみと はなしたのを おぼえてるよ! ぼくは この しまに すむ ことに したんだ。",
   "きみは けっきょく いえに かえれなかった んだね。 ざんねん だよ。"]),
 (0x98cb, b'I have been trapped', 197, ["ずっと ここに とじこめられてる。 なにも ない。 からっぽの せかいが どこまでも つづくんだ!",
   "じっけんに でた おれいに はかせが ふうせんを くれるって いったのに...",
   "もう もらえない よね?"]),
 (0x9991, b'Sometimes I feel', 57, ["ときどき でっかい けいさんきの なかに いる きが するよ。"]),
 (0x99cb, b"I've been wandering", 216, ["この さばくを ずっと さまよってる。",
   "「おわらない さばく」を あげるって いわれた とき へんだと きづく べき だった。",
   "それに じの れんしゅうも しなきゃ。"]),
 (0x9aa4, b'What if those', 210, ["あの かいぶつが にげだしたら どうしよう? こわいよ!",
   "「みかたが ふえる」って いわれたのに ふえたのは てき ばかり...",
   "ことばって こわいね。"]),
 (0x9b77, b'Never trust', 60, ["じぶんだけの オアシスを くれる はかせは しんじちゃ だめだよ。"]),
 (0x9bb4, b'"Just put this', 169, ["「ちょっと これを つけて」って かれは いった。 かんたんな じっけん だって。",
   "あとは だれにも じゃま されないって いってた。 こういう いみ だとは おもわなかった!"]),
 (0x9c5e, b'I always wanted my own', 240, ["うみべの いえが ずっと ほしかったんだ!",
   "でも ほら、 ほんとうの せかいに ある と おもってた。",
   "うますぎる はなし だと きづく べき だった。"]),
 (0x9d4f, b'This area feels', 201, ["ここは すごく ふあんてい な きが する。",
   "「ふあんてい って どんな かんじか なんで わかるの?」 だって?",
   "2020ねんを いきぬいたからね!"]),
 (0x9e19, b'This is MY castle', 313, ["ここは ぼくの おしろ! ぜんぶ ぼくの もの!",
   "きみは よんで ないよ! でていけ!",
   "ぼくの しまに でぐちが ない? いらないよ。",
   "なら ぼくと ぼくの かぎと ずっと ここに いれば いい!"]),
 (0x9f53, b"I always said I'd", 325, ["100まん ドル もらえたら おおきな いえに すむって ずっと いってたんだ。",
   "だから その はなしが きた とき すぐ とびついた!",
   "ほんとうの はなし だったのには びっくり! とくべつな めがねを かける だけ だったんだ。",
   "で、 いまは ここ。 いえが ある だけ ましか。"]),
 (0xa099, b'There is a puppy', 42, ["あの たてものに こいぬが いるよ!!!!"]),
 (0xa0c4, b'If you touch that radio', 158, ["あっちの ラジオに さわると ときどき がめんが ゆれるんだ! くらくら するよ...",
   "え? がめんって なに? せかいの ことだよ! きょうは けいさんきの やりすぎ だ..."]),
 (0xa163, b'They enticed me', 120, ["やすみを あげるって いわれて じっけんに でたんだ!",
   "こんな つもり じゃ なかった。"]),
 (0xa1dc, b'I was promised a private', 160, ["じっけんに でたら じぶんの ひこうきを くれるって やくそく だった!",
   "もちろん くちやくそく でね。 それで いまは このとおり..."]),
]
DIALOG = [(a, dialog(a, h, n, pg)) for a, h, n, pg in D]

# ---------- put_str の 文字 (同じ 長さに 空白で そろえる) ----------
def putstr(at, old, new, col=None):
    # col: put_str の 書きはじめの 列。あれば 画面の まん中 (列 16) に そろえる。なければ 左づめ
    assert d[at:at + len(old) + 1] == old + b'\0', old
    l = 0 if col is None else 16 - (len(new) + 1) // 2 - col
    assert l >= 0 and l + len(new) <= len(old), new
    d[at:at + len(old)] = txt(' ' * l + new + ' ' * (len(old) - l - len(new)))
PUT = [
 (0x8115, b'You blacked out!',         "きを うしなった!", 8),
 (0x8126, b' You find yourself awake', "きが つくと みおぼえの", 3),
 (0x813f, b'   in a familiar place',   "ばしょに いた。", 3),
 (0x8156, b'  That must have been',    "あれは わるい", 3),
 (0x816c, b'      a nightmare',        "ゆめ だったんだ。", 3),
 (0x9339, b'Continue',                 "つづける", None),
 (0x9342, b'Restore last checkpoint',  "まえの ちてんから やりなおす", None),
]
for a, o, n, al in PUT: putstr(a, o, n, al)

# ---------- 名前表の 画面 ----------
def row(k, r, c0, text, c1=None):         # 行 r の 列 c0 から 書く。c1 まで (c1 を こえない) を 空白で 消す
    nam = NAM[k][0]; t = enc(text); c1 = c0 + len(t) - 1 if c1 is None else c1
    assert c0 + len(t) - 1 <= c1 and all(x < 0x60 for x in nam[r * 32 + c0:r * 32 + c1 + 1]), (k, r, text)
    nam[r * 32 + c0:r * 32 + c1 + 1] = t + bytes(c1 - c0 + 1 - len(t))
def head(k, r, text):                       # わくの 上の 見出し 「# Story ####」
    nam = NAM[k][0]; i = r * 32
    assert nam[i + 1] == 0xe0 and nam[i + 30] == 0xe1
    t = enc(' ' + text + ' '); nam[i + 2:i + 30] = t + bytes([0xf6]) * (28 - len(t))
def body(k, rows, c0=3, c1=28):
    for r, text in rows.items(): row(k, r, c0, text, c1)
center = lambda s, w=32: (w - len(s)) // 2
# 題
row('title', 9, 2, ' ' * center('- スタートで はじめる -', 28) + '- スタートで はじめる -', 29)
S = 'にほんごばん (ひこうしき)'
assert not any(NAM['title'][0][7 * 32:8 * 32])
row('title', 7, center(S), S)
# おはなし
head('intro', 2, 'おはなし')
body('intro', {4: "「かんたんな じっけん だよ。", 5: " これを 2ふん つけて いて。", 7: " そのあとで ぼくの こいぬと",
               8: " あそんで いいよ!」", 10: "なんにち たっても まだ", 11: "ふしぎな せかいに いる。",
               13: "こいぬにも あえて いない!", 14: ""}, 2, 28)
head('intro', 19, 'そうさ')
row('intro', 21, 3, "じゅうじキー", 18); row('intro', 21, 21, "うごく", 28)
row('intro', 22, 3, "A ボタン", 18);    row('intro', 22, 21, "しらべる", 28)
# おわり
head('ending', 2, 'おはなし')
body('ending', {4: "こいぬに ついて いくと", 5: "ちかくの ドアの さきに", 6: "むかしの でんわが あった。",
                8: "じゅわきを とると きみは", 9: "じっけんしつで めを さました。", 10: "じかんは すこしも たって いない。",
                12: "あまり おぼえて いないけど", 13: "じっけんは せいこう した", 14: "みたいだ。",
                16: "でも さいごに いぬを", 17: "なでられたから いいか!"}, 3, 29)
row('ending', 26, 2, "    やられた:", 10)         # 数字は 列 11・12 に ゲームが 書く
# ひかりの ちゅうい
head('epilepsy', 2, 'ひかりの ちゅうい')
body('epilepsy', {4: "がめんが ちかちか ひかる", 5: "ところが あります。", 6: "ひとに よっては ほっさが",
                  7: "おきる ことが あります。", 10: "ほっさが おきやすい ひとは", 11: "きを つけて あそんで",
                  12: "ください。", 14: "ぐあいが わるく なったら", 15: "すぐに あそぶのを やめて",
                  16: "おいしゃさんに そうだん して", 17: "ください。"}, 3, 28)
# 題の 画面は 1 行 ふえて 元の 場所 (466 バイト) に 入らない ので、固定バンク ($C000〜) の うしろの 空き
# ($F707〜$FBFF。DATA ($F628〜、223 バイト) の あと、DMC ($FC00) の 前の 0 うめ) に 置き、
# vram_unrle(title) の 「lda #<title / ldx #>title」 (題の バンクの 中、1 か所) を そこに 向ける
FIX = 16 + 7 * 16384 - 0xc000                    # 固定バンクの CPU 番地 → ファイルの 位置
NEWTITLE = 0xf710
assert not any(d[FIX + 0xf707:FIX + 0xfc00])
REF = 0xb2aa
assert d[REF:REF + 4] == bytes([0xa9, 0xd8, 0xa2, 0xf2]) and SCREENS['title'] - FIX == 0xf2d8
for k, a in SCREENS.items():
    nam, n = NAM[k]; nb = rle(bytes(nam)); assert unrle(nb)[0] == nam
    if k == 'title':
        assert NEWTITLE + len(nb) <= 0xfc00
        d[FIX + NEWTITLE:FIX + NEWTITLE + len(nb)] = nb
        d[REF + 1] = NEWTITLE & 255; d[REF + 3] = NEWTITLE >> 8
        continue
    assert len(nb) <= n, (k, len(nb), n)
    d[a:a + n] = nb + bytes(n - len(nb))

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(FREE)))
if os.environ.get('DUMP'):
    json.dump({'tiles': {c: t for c, t in TILES.items()}, 'dialog': [[hex(a), p] for a, p in DIALOG]},
              open(os.environ['DUMP'], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
