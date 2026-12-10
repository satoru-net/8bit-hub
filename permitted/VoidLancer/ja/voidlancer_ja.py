# VOID LANCER (Riyoway、MIT) の 画面の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは メールで 翻訳の 許可を もらった。
# usage: python3 voidlancer_ja.py [out.nes]
#
# しくみ (変えるのは 画面の データ (ネームテーブル) と BG の 絵 (CHR) だけ。コードは 1 バイトも 変えない)
#  - NROM (mapper 0)、PRG 32K / CHR 8K。BG の 絵は CHR の 前半 4K ($0000)、スプライトは 後半 4K ($1000)
#  - 文字は 「ASCII コード = タイル番号」 (tools/gen_assets.py の put_text)。画面は 1 枚 1024 バイトの
#    ネームテーブルを そのまま ROM に 入れて あり (src/main.asm の .incbin)、コードは それを $2007 に 書くだけ
#  - かなの 字形 (美咲フォント 8x8、kana8.json) は、6 枚の 画面の どれも 使って いない BG タイル
#    (英小文字 a〜z の 重複・記号・使わない 数字) に 置く。元の 字と 同じ 色 3 (面 0 と 1 に 同じ 形)
#  - 文字を 書きかえる 画面は 題・ゲームオーバー・クリアの 3 枚。文の 場所は 元と 同じ 行。
#    元の 文が あった マスは まず 0 (空白) に して、新しい 文を 中央に 書く
#  - プログラムは $2007 を 読まない (CHR を 読まない)。ネームテーブルを 読むのは 画面を 出す ときだけ。
#    だから 音・乱数・RAM は 元と 同じ (JSNES で 同じ 入力の RAM と 音を くらべて 確認)
#  - 英語の まま: ロゴ 「VOID LANCER」、START、1 PLAYER、FINAL SCORE、「// 01」
import sys, os, json, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'voidlancer.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'voidlancer_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == '811d61262ed7bd778f20727360b1ed8e', '元の ROM が ちがう (v1.0.0、コミット 3eb8753)'
assert d[:8] == b'NES\x1a\x02\x01\x01\x00' and len(d) == 16 + 0x8000 + 0x2000   # NROM-256、CHR 8K
P, C = 16, 16 + 0x8000
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
NT = {'title': 0xa040, 'stage1': 0xa440, 'stage2': 0xa840, 'stage3': 0xac40, 'gameover': 0xb040, 'win': 0xb440}
def nt_off(name): return P + NT[name] - 0x8000
def cell(name, row, col): return nt_off(name) + row * 32 + col

# ======================================================================
# かなを 置く タイル: どの 画面も 使わない もの だけ
# ======================================================================
USED = set()
for name in NT: USED |= set(d[nt_off(name):nt_off(name) + 960])
SLOTS = list(range(0x61, 0x7f)) + list(range(0x5b, 0x61)) + list(range(0x21, 0x28)) + \
        list(range(0x2a, 0x2f)) + list(range(0x32, 0x40))
assert not USED & set(SLOTS)
KEEP = set(' ()/01')                             # 新しい 文で 使う 元の 字 (かなは 置かない)
assert not {ord(c) for c in KEEP} & set(SLOTS)
TILES = {}
def tile(c):
    if c == ' ': return 0x20
    if c in KEEP: return ord(c)
    if c not in TILES:
        assert len(TILES) < len(SLOTS), 'タイルが 足りない'
        t = SLOTS[len(TILES)]; TILES[c] = t
        g = bytes(FONT[c]); a = C + t * 16
        d[a:a + 8] = g; d[a + 8:a + 16] = g
    return TILES[c]

def put(name, row, old_col, old, new, col=None):
    # 元の 文 (old) が (row, old_col) に ある ことを たしかめて 消し、new を 書く。
    # col を 書かなければ、カードの 中 (列 8〜23) の まん中に 置く
    o = cell(name, row, old_col)
    assert bytes(d[o:o + len(old)]) == old.encode(), (name, row, old)
    d[o:o + len(old)] = bytes(len(old))
    if col is None: col = 8 + (16 - len(new)) // 2
    assert 0 <= col and col + len(new) <= 32
    o = cell(name, row, col)
    for k, c in enumerate(new): d[o + k] = tile(c)

# ======================================================================
# 1. 題の 画面
# ======================================================================
put('title', 9, 7, 'VOID SIGNAL DIVISION', 'ボイド しんごう ぶたい')
put('title', 23, 10, 'FIRE', 'ショット', col=10)            # A ボタン (列 8 の まるの 右)
put('title', 23, 20, 'PULSE', 'ボム', col=20)               # B ボタン (列 18 の まるの 右)
put('title', 27, 8, 'VOID SIGNAL // 01', 'ボイド しんごう // 01')
# 足す 文: 行 25 (星だけの 行) の 列 9〜21 に 「にほんごばん (ひこうしき)」 (元の 星 1 つが 消える)
o = cell('title', 25, 9)
assert all(b in (0, 1, 2, 3) for b in d[o:o + 13])          # 星 (タイル 1〜3) か 空白 だけ
put('title', 25, 9, '', 'にほんごばん (ひこうしき)')

# ======================================================================
# 2. ゲームオーバー
# ======================================================================
put('gameover', 10, 10, 'LANCER LOST', 'ランサーを うしなった')
put('gameover', 13, 9, 'SIGNAL DEAD', 'しんごうが とだえた')
put('gameover', 15, 8, 'RETRY THE VOID', 'もう いちど ボイドへ')
put('gameover', 20, 10, 'PRESS START', 'スタートを おしてね')

# ======================================================================
# 3. クリア
# ======================================================================
put('win', 10, 9, 'CORE SILENCED', 'コアは しずまった')
put('win', 13, 7, 'MISSION COMPLETE', 'にんむ かんりょう')
put('win', 15, 9, 'VOID IS QUIET', 'ボイドは しずかに なった')
put('win', 20, 10, 'PRESS START', 'スタートを おしてね')
# 元は 「MISSION COMPLETE」が カードの 左の わく (列 7、タイル 30) に かぶって いた。文が 短く なったので わくを もどす
assert d[cell('win', 12, 7)] == 30 and d[cell('win', 14, 7)] == 30
d[cell('win', 13, 7)] = 30

open(OUT, 'wb').write(d)
print('かな %d 字 (のこり %d タイル)' % (len(TILES), len(SLOTS) - len(TILES)))
print(''.join(sorted(TILES)))
print('md5', hashlib.md5(d).hexdigest())
