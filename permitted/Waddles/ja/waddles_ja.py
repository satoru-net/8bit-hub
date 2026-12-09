# Waddles the Duck (IGW Games / Sarah Parker、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 waddles_ja.py [out.nes]
#
# しくみ (UNROM 64K、CHR は RAM)
#  - 話の 画面 (はじめの 話 3 まい・おわり 2 とおり × 5 まい・クレジットの 最後の 1 行) の 名前表 (バンク 2、PackBits) の
#    文字の 行 (16〜27) を かなに 書きかえ、元と 同じ 場所に 詰めなおす (元より 大きく ならない ことを 確かめる)
#  - 題の 画面の 名前表 (固定バンク $F956、70 バイト) は 行 25 に 「にほんごばん (ひこうしき)」を 足して
#    固定バンクの 空き ($FD10〜) に 置き、指して いる 所を 書きかえる
#  - メニューの かなの 字形 (92 字) は、メニューの 絵で 空いて いる タイルへ、load_menu の すぐ あとに VRAM へ 写す
#    (字形は バンク 1 の 空き $B7C0〜)。はじめの 話・題・おわりの 3 か所だけ。「READY!」の 画面は 元の まま
#  - ゲーム中の はかせとの 会話 (バンク 2 に そのまま 入って いる 文字) は 同じ 長さで 書きかえる。かなの 字形 (57 字) は
#    ゲーム中は 画面に 出ない タイル $80〜$BF (次元の 切りかえの 元の 絵。切りかえは ROM から 読む ので VRAM の ほうは
#    使われない) に、面の 絵を 読みこむ load_graphics_data の すぐ あとで 写す (字形は バンク 0 の 空き $B590〜)
#  - 写す 手続きは 固定バンクの 空きに 置く。A・X だけ 使い、RAM は 使わない (バンクは currentBank に もどす)
#  - ロゴ・「Copyright 2016-2017」・クレジット・READY!・GEMS・LEVEL・PRESS START は そのまま
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'waddles.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'waddles_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '055b4c234f2a96273e015a815d6aa9cd', '元の ROM が ちがう'
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
def off(bank, a): return 16 + bank * 0x4000 + (a & 0x3fff)

# ---------- PackBits (2 バイトの 長さ + PackBits。lib/unpkb.asm と 同じ 形) ----------
def unpack(at):
    n = d[at] << 8 | d[at + 1]; i = at + 2; out = bytearray()
    while len(out) < n:
        c = d[i]; i += 1
        if c < 128: out += d[i:i + c + 1]; i += c + 1
        elif c > 128: out += bytes([d[i]]) * (257 - c); i += 1
    assert len(out) == n
    return bytearray(out), i - at
def pack(b):
    # 3 こ 以上 つづく ときだけ くり返しに する (2 こは 文字の 列に まぜる ほうが 短い)
    out = bytearray([len(b) >> 8, len(b) & 255]); lit = bytearray(); i = 0
    def flush():
        nonlocal lit
        while lit: out.append(min(len(lit), 128) - 1); out.extend(lit[:128]); lit = lit[128:]
    while i < len(b):
        j = i
        while j < len(b) and b[j] == b[i] and j - i < 128: j += 1
        if j - i >= 3 or (j - i == 2 and not lit): flush(); out += bytes([257 - (j - i), b[i]]); i = j
        else: lit.append(b[i]); i += 1
    flush(); return bytes(out)

# ---------- かなの 字形 (元の 字と 同じ: 本体 色 2、右下に かげ 色 1) ----------
def glyph(c):
    g = FONT[c]; p0 = bytearray(8); p1 = bytearray(8)
    for y in range(8):
        body = g[y]
        sh = ((g[y - 1] >> 1) if y > 0 else 0) & ~body & 0xff     # 1 ドット 右下の かげ
        p1[y] = body; p0[y] = sh
    return bytes(p0 + p1)

# ======================= メニューの 文字 =======================
MENU_CHR = off(1, 0xaf63)                    # menu_chr_data (title_tiles.chr.pkb)
assert d[MENU_CHR:MENU_CHR + 2] == b'\x10\x00'
menu, MENU_LEN = unpack(MENU_CHR)
MENU0 = bytes(menu)
assert MENU_LEN == 2134 and d[MENU_CHR + MENU_LEN:MENU_CHR + MENU_LEN + 3] == b'\x4c\x00\xc0'   # jmp reset
assert not any(d[MENU_CHR + MENU_LEN + 3:off(1, 0xbfff) + 1])
def mchar(c):                                   # write_string と 同じ 割り当て (英数字と 記号)
    if c == ' ': return 0x00
    if 'A' <= c <= 'Z': return 0xe1 + ord(c) - 65
    if '0' <= c <= '9': return 0xd0 + ord(c) - 48
    return {'.': 0xfc, ':': 0xda, '/': 0xdb, '!': 0xdc, '?': 0xde, '(': 0xfb, ')': 0xfd, '-': 0xc9, ',': 0xcd}.get(c)

# 話の 画面 (名前表、バンク 2) と その 文。行は 画面の 行 (title_2_half だけ 半分の 表 → 行 -14)
NAM = {   # 名前: (ROM の 場所, 元の 長さ, {行: 文})
 'title_0': (0x98fa, 481, {
    16: "あるひ、ワドルズ という アヒルは",
    17: "かぞくと いけに いました。",
    18: "むすこの たんじょうびが すぎた",
    19: "ばかりで、みんなで にんげんに",
    20: "パンを もらいに いく ところ",
    21: "でした。",
    23: "そのとき とつぜん、たいへんな",
    24: "ことが おきました。",
    26: "ぴかっと ひかりが はしって、",
    27: "なにもかも きえて しまったのです!"}),
 'title_1': (0x9b24, 542, {
    16: "しんぱいに なった ワドルズは",
    17: "いけを でて、さいしょに あった",
    18: "アヒルに たすけを もとめました。",
    20: "「すみません、わたしの つまや",
    21: "こどもを みませんでしたか?」",
    22: "と ワドルズは たずねました。",
    24: "「ハワード、きみに こどもは",
    25: "いないよ。きょうは いちにちじゅう",
    26: "ひとりで いけに ういて いたよ。",
    27: "だいじょうぶかい?」"}),
 'title_2_half': (0x9d73, 306, {
    16: "あわてた ワドルズは、じかんを",
    17: "たびする ひとを しらないか",
    18: "アヒルに たずねました。",
    20: "「そうだなあ、クワック はかせが",
    21: "なんねんも ためして いるよ。",
    22: "きいろい ほうせきが あれば",
    23: "どこへでも いけると いつも",
    24: "はなして いる。」と アヒルは",
    25: "こたえました。",
    26: "ワドルズは おれいを いうと、",
    27: "すぐに でかけました。"}),
 'bad_ending_0': (0xa762, 461, {
    16: "テレポーターに のった ワドルズが",
    17: "めを あけると、そこは よく",
    18: "しって いる みずうみでした。",
    20: "「パパ!?」 おとなに なった 2わの",
    21: "アヒルが さけんで、いちもくさんに",
    22: "かけよって きました。",
    24: "「もう あえないと おもってた!」",
    25: "と ふたりは さけびました。"}),
 'bad_ending_1': (0xa979, 434, {
    16: "「ふたりとも おおきく なったね。",
    17: "りっぱに なって うれしいよ。」",
    18: "と ワドルズは いいました。",
    20: "「ママは いるかい?」と かれは",
    21: "たずねました。",
    23: "「ママは きょねん なくなったんだ。",
    24: "ごめんね、パパ。」と むすこが",
    25: "しずかに こたえました。"}),
 'bad_ending_2': (0xab8d, 449, {
    16: "「ドナルドは どこ? げんきに",
    17: "して いるかい?」と ワドルズは",
    18: "つづけて たずねました。",
    20: "すこし だまった あと、むすめが",
    21: "こたえました。「ドナルドは",
    22: "なんしゅうかんか まえに みちを",
    23: "わたって いて けがを したの。",
    24: "パパ... たすからなかったの。",
    25: "ほんとうに ごめんなさい。」"}),
 'bad_ending_3': (0xad4e, 477, {
    16: "「それで パパは どう したの?",
    17: "きゅうに いなく なって。」",
    18: "と むすめは つづけました。",
    20: "「しょうじき いうと、よく",
    21: "わからないんだ。」と ワドルズ。",
    23: "「また ふたりに あえて ほんとうに",
    24: "うれしいよ。これからは できる",
    25: "かぎり、ずっと そばに いるよ。」",
    26: "と かれは いいました。"}),
 'bad_ending_4': (0xaf2b, 527, {
    16: "ワドルズは ときどき おもいました。",
    17: "もっと じかんを かけるか、",
    18: "ほうせきを もっと あつめて いたら",
    19: "もっと よく なったのでは",
    20: "ないか と。",
    22: "それでも ワドルズと かぞくは",
    23: "しあわせに くらし、なくした",
    24: "じかんを すぐに とりもどしました。",
    26: "こうして アヒルの ワドルズの",
    27: "おはなしは おしまい です。"}),
 'good_ending_0': (0xb551, 238, {
    16: "ワドルズが みずに ふれた とたん、",
    17: "めの まえが まっくらに なりました。",
    18: "めを あけようと しても、",
    19: "なにも おきません。",
    22: "それから しずかに なりました。",
    23: "ながい、ぶきみな しずけさ でした。"}),
 'good_ending_1': (0xb63f, 453, {
    16: "やがて さけびごえが きこえて、",
    17: "つまと こどもたちが みえて きました。",
    20: "「だいじょうぶ?",
    21: "かみなりに うたれたのよ!",
    22: "きこえる!?」",
    24: "めが みえる ように なると、",
    25: "ワドルズの かおに えがおが",
    26: "うかびました。"}),
 'good_ending_2': (0xb804, 468, {
    16: "まるで きせきの ようでした。",
    17: "でかけてから まだ 5ふんも",
    18: "たって いなかったのです。",
    20: "ちからを ふりしぼって、かれは",
    21: "いいました。「だいじょうぶ。",
    22: "ここに いるよ。」 みんなの かおに",
    23: "ほっと した ようすが",
    24: "うかびました。"}),
 'good_ending_3': (0xb9d8, 464, {
    16: "つぎに むすめが ききました。",
    17: "「どうして わらって いるの?」",
    20: "ワドルズは すこし だまってから",
    21: "こたえました。「もう だめかと",
    22: "おもったんだ。また みんなに",
    23: "あえて、まだ ここに いられて",
    24: "ほんとうに うれしいんだよ。」"}),
 'good_ending_4': (0xbba8, 539, {
    16: "ワドルズと かぞくは その あと",
    17: "しあわせに くらしました。",
    19: "かれは この ことを だれにも",
    20: "はなしませんでした。そのうち、",
    21: "ほんとうに あった ことなのか",
    22: "わからなく なって きました。",
    24: "でも それは どうでも よかった",
    25: "のです。ワドルズは 2どめの",
    26: "チャンスを もらいました。それが",
    27: "かれに とって すべて でした。"}),
 'credits_1': (0xb2be, 367, {
    26: "     あそんで くれて ありがとう!"}),
}
TITLE_NOTE = "にほんごばん (ひこうしき)"

# かなの タイル: メニューの 絵で 空いて いて、どの 名前表でも 使わない タイル
FREE = [t for t in range(1, 0xd0) if not any(menu[t * 16:t * 16 + 16])]
EMPTY = {t for t in range(256) if not any(MENU0[t * 16:t * 16 + 16])}
def blank_empty(nb, n):                                # 書きなおす 画面では、空の タイルを ぜんぶ 0 に そろえる (見た目は 同じ)
    for i in range(n):
        if nb[i] in EMPTY: nb[i] = 0
used = set()
for name, (a, n, rows) in NAM.items():                 # 文字の 行 (16〜27) は 書きなおす ので 数えない
    nb, ln = unpack(off(2, a)); assert ln == n, name
    blank_empty(nb, min(len(nb), 960))
    k = 2 if name == 'title_2_half' else 16
    if name == 'credits_1': nb[26 * 32:27 * 32] = bytes(32)
    else: nb[k * 32:(k + 12) * 32] = bytes(12 * 32)
    used |= set(nb[:960])
title_nam, TITLE_LEN = unpack(off(3, 0xf956)); assert TITLE_LEN == 70; used |= set(title_nam)
for a in (0xb13a, 0xb42d, 0xb51f):                     # credits_0・the_end・the_end_question
    nb, _ = unpack(off(2, a)); used |= set(nb)
FREE = [t for t in FREE if t not in used]
MT = {}
def mtile(c):
    v = mchar(c)
    if v is not None: return v
    if c not in MT:
        assert FREE, 'メニューの タイルが 足りない'
        t = FREE.pop(0); MT[c] = t; menu[t * 16:t * 16 + 16] = glyph(c)
    return MT[c]

TEXT_TILES = set(range(0xc9, 0x100)) | EMPTY            # 文字の 行に あって よい タイル (文字・記号・空)
for name, (a, n, rows) in NAM.items():
    at = off(2, a); nb, _ = unpack(at)
    half = name == 'title_2_half'; base = -14 if half else 0
    ROW0 = bytes(nb)
    blank_empty(nb, min(len(nb), 960))
    for r in range(16, 28) if name != 'credits_1' else (26,):
        rr = r + base
        assert set(ROW0[rr * 32:rr * 32 + 32]) <= TEXT_TILES, (name, r)
        new = bytearray(32)
        if r in rows:
            t = rows[r]; assert len(t) <= 28, (name, r, len(t))
            for i, c in enumerate(t): new[2 + i] = mtile(c)
        nb[rr * 32:rr * 32 + 32] = new
    pk = pack(nb); assert len(pk) <= n, (name, len(pk), n)
    d[at:at + n] = pk + bytes(n - len(pk))

# 題の 画面: 行 25 に 「にほんごばん (ひこうしき)」
assert not any(title_nam[25 * 32:26 * 32])
c0 = (32 - len(TITLE_NOTE)) // 2
for i, c in enumerate(TITLE_NOTE): title_nam[25 * 32 + c0 + i] = mtile(c)
tpk = pack(title_nam)
FIX_FREE = 0xfd10                                   # 固定バンクの 空き ($FD10〜$FFBF、STUB の 前)
assert d[off(3, 0xfd00):off(3, 0xfd10)] == bytes(range(16)) and not any(d[off(3, FIX_FREE):off(3, 0xffc0)])
TITLE_AT = FIX_FREE
d[off(3, TITLE_AT):off(3, TITLE_AT) + len(tpk)] = tpk
p = off(3, 0xf2a7); assert d[p:p + 8] == bytes([0xa9, 0x56, 0x85, 0x24, 0xa9, 0xf9, 0x85, 0x25])   # store #<title_screen_base ...
d[p + 1] = TITLE_AT & 255; d[p + 5] = TITLE_AT >> 8

# ======================= ゲーム中の はかせとの 会話 =======================
A0, Z0 = 0xe6, 0xdc                                 # GAME_TILE_A / GAME_TILE_0
def gchar(c):
    if c == ' ': return Z0 - 13
    if c == '-': return 0xca                        # 枠の 線 (名前の うしろを 消す)
    if 'A' <= c <= 'Z': return A0 + ord(c) - 65
    if '0' <= c <= '9': return Z0 + ord(c) - 48
    return {'.': Z0 - 1, ',': Z0 - 20, ':': Z0 - 3, '/': Z0 - 2, '!': Z0 - 21, '?': Z0 - 5, "'": Z0 - 6}.get(c)
GT = {}; GFREE = list(range(0x80, 0xc0))
def gtile(c):
    v = gchar(c)
    if v is not None: return v
    if c not in GT:
        assert GFREE, 'ゲーム中の タイルが 足りない'
        GT[c] = GFREE.pop(0)
    return GT[c]
PROF, WAD = " はかせ -", " ワドルズ ---"
TALK = [   # (ROM の 場所, 元の 長さ, 文)。会話は 1 行 30 字 まで、3 行
 (0x85a9, 6, PROF),
 (0x85f0, 96, ["ワドルズ、よく きたね!", "この そうちで むかしに", "もどる ことが できるよ。"]),
 (0x867a, 96, ["とても せいかく とは いえないが、", "きみの じだいの ちかくまでは", "いける はずだ。"]),
 (0x8704, 9, WAD),
 (0x874e, 96, ["わたしの じだいの ちかく?"]),
 (0x87d8, 11, PROF),
 (0x8824, 96, ["そうだ。ずれは だいたい...", "50ねん くらいかな。"]),
 (0x88ae, 9, WAD),
 (0x88f8, 96, ["それより ちかくは むり なの?"]),
 (0x8982, 9, PROF),
 (0x89cc, 96, ["もっと じかんと ほうせきが あれば", "もっと ちかく できるが、", "なんねんも かかって しまう。"]),
 (0x8a56, 96, ["じゅんびは いいかね?"]),
 (0x8ae5, 6, PROF),
 (0x8b2c, 96, ["ワドルズ、よく きたね!"]),
 (0x8bb6, 96, ["うえの きかいを つかえば、", "きみが つれて いかれた その ひ、", "その じかんに もどれるんだ。"]),
 (0x8c40, 9, WAD),
 (0x8c8a, 96, ["すごい!"]),
 (0x8d14, 9, PROF),
 (0x8d5e, 96, ["ただし、ひとつ もんだいが ある..."]),
 (0x8de8, 9, PROF),
 (0x8e32, 96, ["そこを とおると、せかいを", "いどうする ちからが なくなる。"]),
 (0x8ebc, 9, PROF),
 (0x8f06, 96, ["まわりの せかいが すこし", "おかしく なるかも しれない。"]),
 (0x8f90, 9, PROF),
 (0x8fda, 96, ["みちが しらない ものに なって", "いても、きみが いた ときと", "ばしょへ もどるんだ。"]),
 (0x9064, 9, PROF),
 (0x90ae, 96, ["そこに つけば、もとの", "じかんへ かえれる。"]),
 (0x9138, 9, WAD),
 (0x9182, 96, ["また みんなに あえるの?"]),
 (0x920c, 9, PROF),
 (0x9256, 96, ["うまく いけば、きっと。"]),
 (0x92e0, 9, WAD),
 (0x932a, 96, ["それが きければ いいんだ。"]),
 (0x93b4, 9, WAD),
 (0x93fe, 93, ["じゅんびは できたよ。"]),
 (0x9485, 9, PROF),
 (0x94cf, 96, ["がんばれ、ワドルズ。"]),
]
TALK_OUT = []
for a, n, t in TALK:
    at = off(2, a) + 3
    assert d[at - 3] == 0x4c and (d[at - 2] | d[at - 1] << 8) == a + 3 + n, hex(a)
    if isinstance(t, str):                          # 名前 (左の 線の あとから、同じ 長さ)
        t = (t + '-' * n)[:n] if n > len(t) else t
        assert len(t) == n, (t, n)
        b = bytes(gtile(c) for c in t)
    else:
        s = ''
        for line in t: assert len(line) <= 30, line; s += line.ljust(32)
        s = s.ljust(96)[:n]
        assert len(t) <= 3
        b = bytes(gtile(c) for c in s)
    d[at:at + n] = b; TALK_OUT.append((a, b))

# ======================= 字形を VRAM に 書く 手続き (固定バンクの 空きに 置く) =======================
# 画面を 止めて いる あいだに 呼ばれる 手続きの すぐ あとに、ROM の 字形を VRAM に 写す。A・X だけ 使い、RAM は 使わない
IDENT = 0xfd00                                      # identity16 (UNROM の バンク切りかえ用 0〜15 の 表)
def upload_after(target, bank, runs):
    c = bytearray([0x20, target & 255, target >> 8,          # jsr target
                   0xa9, bank, 0x8d, (IDENT + bank) & 255, (IDENT + bank) >> 8])   # lda #bank / sta identity16+bank
    for vaddr, src, n in runs:
        while n > 0:
            k = min(n, 256)
            c += bytes([0xad, 0x02, 0x20, 0xa9, vaddr >> 8, 0x8d, 0x06, 0x20, 0xa9, vaddr & 255, 0x8d, 0x06, 0x20])
            c += bytes([0xa2, 0x00, 0xbd, src & 255, src >> 8, 0x8d, 0x07, 0x20, 0xe8])     # ldx #0 / lda src,x / sta $2007 / inx
            c += bytes([0xe0, k, 0xd0, 0xf5]) if k < 256 else bytes([0xd0, 0xf7])           # (cpx #k) / bne
            n -= k; vaddr += k; src += k
    c += bytes([0xa6, 0x55, 0x8a, 0x9d, IDENT & 255, IDENT >> 8, 0x60])  # ldx currentBank / txa / sta identity16,x / rts
    return c
def redirect(call, old, new):
    p = off(3, call); assert d[p:p + 3] == bytes([0x20, old & 255, old >> 8]), hex(call)
    d[p + 1] = new & 255; d[p + 2] = new >> 8

# メニューの かな: 字形は バンク 1 の 空き ($B7C0〜) に 置き、load_menu の あとで 写す。
# 「READY!」の 画面の load_menu だけは そのまま (元の 絵で 足りる。ここで 手間が ふえると 1 フレーム おくれる ため)
MDATA = 0xb7c0
assert not any(d[off(1, 0xb7bc):off(1, 0xbfff) + 1])
md = bytearray(); runs = []
for t in sorted(MT.values()):
    if runs and runs[-1][0] + runs[-1][2] == t * 16: runs[-1][2] += 16
    else: runs.append([t * 16, MDATA + len(md), 16])
    md += menu[t * 16:t * 16 + 16]
assert MDATA + len(md) <= 0xc000
d[off(1, MDATA):off(1, MDATA) + len(md)] = md
LOAD_MENU = 0xf1b0
assert d[off(3, LOAD_MENU):off(3, LOAD_MENU) + 10] == bytes.fromhex('a900852c852da52229f8')
CODE_AT = TITLE_AT + len(tpk)
mcode = upload_after(LOAD_MENU, 1, runs)
d[off(3, CODE_AT):off(3, CODE_AT) + len(mcode)] = mcode
for call in (0xf7cf, 0xf28e, 0xf92c):             # show_title (はじめの 話)・load_title・game_end。load_ready ($F892) は そのまま
    redirect(call, LOAD_MENU, CODE_AT)

# ゲーム中の かな: 字形は バンク 0 の 空き ($B590〜) に 置き、load_graphics_data の あとで VRAM $0800〜 に 写す
GDATA = 0xb590
assert d[off(0, 0xb584):off(0, 0xb587)] == b'\x4c\x00\xc0' and not any(d[off(0, 0xb587):off(0, 0xbfff) + 1])
gd = bytearray()
for c, t in sorted(GT.items(), key=lambda x: x[1]): gd += glyph(c)
d[off(0, GDATA):off(0, GDATA) + len(gd)] = gd
LGD = 0xc0b6
GCODE_AT = CODE_AT + len(mcode)
gcode = upload_after(LGD, 0, [(0x0800, GDATA, len(gd))])
assert GCODE_AT + len(gcode) <= 0xffc0
d[off(3, GCODE_AT):off(3, GCODE_AT) + len(gcode)] = gcode
redirect(0xe6b7, LGD, GCODE_AT)                    # show_level の jsr load_graphics_data

open(OUT, 'wb').write(d)
print('メニューの かな %d 字 (のこり %d、%d か所) / ゲーム中の かな %d 字 (のこり %d) / 固定バンク %d バイト'
      % (len(MT), len(FREE), len(runs), len(GT), len(GFREE), len(tpk) + len(mcode) + len(gcode)))
