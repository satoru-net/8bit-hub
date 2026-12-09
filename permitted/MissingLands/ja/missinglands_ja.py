# Missing Lands (IGW Games (Sarah Parker)、MIT) の 文字を 日本語に 差しかえる (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 missinglands_ja.py [out.nes]
#
# しくみ
#  - 画面の 文は すべて put_str(NTADR_A(x,y), "...") (src/title.c)。文字列は バンク 0 の $8003〜$8287 に
#    0 で 区切って 並んで いる。ここを 日本語の 文字列で 詰めなおし、put_str を 呼ぶ ところ
#    (lda #<文字列 / ldy #0 / sta (sp),y / iny / lda #>文字列 / sta (sp),y / jsr put_str) の 番地を 書きかえる。
#    まん中に そろえる 行だけ 名前表の 番地 (lda #下位 / ldy #2 …) も 書きかえる
#  - put_str は 「文字コード - $20」を タイルに する。かなは CHR バンク 0 (題・説明の 画面で 使う 表) の
#    空いた タイル $60〜 に 置き、文字列には タイル + $20 を 入れる (タイル $E0 は 0 に なるので 使わない)
#  - 英数字と 記号 (! ? - ( ) :) は 元の フォントを そのまま 使う
#  - 遊ぶ 画面の 下の 「Health:」「World Chunks:」は vram_put の 即値なので、即値を かなの タイルに かえる。
#    かなは CHR バンク 2 (遊ぶ 画面の 表) の 空いて いて、どの ステージの マップでも 使わない タイル に 置く
#  - 題の 画面に 「にほんごばん (ひこうしき)」 を 足す。呼び出しを ふやさない ため、ビルド情報 3 行の うち
#    いちばん 下の 「Commit counter: 45」 の 呼び出しを、空いて いる 行 9 (題の 下) の この 文に かえる
#  - ゲームの 動きは かえない。RAM も 使いかたは 同じ
import sys, os, json, hashlib, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'missinglands.nes')
ARGS = [a for a in sys.argv[1:] if a != '-t']
OUT = ARGS[0] if ARGS else 'missinglands_ja.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'ea9600ffee6fec0a635d66975d296023', '元の ROM が ちがう'
P = 16; C = 16 + 16 * 0x4000                  # MMC1: PRG 16K x 16、CHR 4K x 4
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
B0 = d[P:P + 0x4000]                           # バンク 0 ($8000〜) … 題・説明の 画面
S0, S1 = 0x8003, 0x8288                        # 文字列の 場所 ($8288 から コード)
PUT_STR = bytes([0x20, 0x2a, 0xce])

# ---------- put_str の 呼び出しを ぜんぶ 集める ----------
calls = []
for m in re.finditer(re.escape(bytes([0x20, 0xa8, 0xd3])), B0):      # jsr decsp4
    i = m.end()
    if B0[i] == 0xa9 and B0[i + 2:i + 7] == bytes([0xa0, 0x02, 0x91, 0x45, 0xc8]):
        ntlo = i + 1; j = i + 7                                     # lda #lo / ldy #2 / sta / iny
    elif B0[i:i + 6] == bytes([0xa9, 0x02, 0xa8, 0x91, 0x45, 0xc8]):
        ntlo = None; j = i + 6                                      # lda #2 / tay (下位が 2 の とき)
    else: continue
    if B0[j:j + 2] == bytes([0x91, 0x45]) and ntlo:                  # 上位 = 下位 の とき は A を そのまま 使う
        nthi = ntlo; ntlo = None; j += 2
    elif B0[j] == 0xa9 and B0[j + 2:j + 4] == bytes([0x91, 0x45]):
        nthi = j + 1; j += 4
    else: continue
    if not (B0[j] == 0xa9 and B0[j + 2:j + 7] == bytes([0xa0, 0x00, 0x91, 0x45, 0xc8])): continue
    slo = j + 1; j += 7
    if not (B0[j] == 0xa9 and B0[j + 2:j + 7] == bytes([0x91, 0x45]) + PUT_STR): continue
    shi = j + 1
    nt = B0[nthi] << 8 | (B0[ntlo] if ntlo else (B0[nthi] if nthi == i + 1 else 2)); s = B0[slo] | B0[shi] << 8
    e = B0.index(0, s - 0x8000); text = B0[s - 0x8000:e].decode()
    calls.append(dict(ntlo=ntlo, nthi=nthi, slo=slo, shi=shi, row=(nt - 0x2000) // 32, col=nt % 32, s=s, text=text))
assert len(calls) == 31, len(calls)
assert sorted(c['s'] for c in calls)[0] == S0
last = max(c['s'] for c in calls); assert B0.index(0, last - 0x8000) + 1 == S1 - 0x8000   # 最後の 文字列の すぐ あとが コード

# ---------- 訳 (元の 文 → (日本語, 列)。列が None なら 元の 列のまま、'c' なら まん中) ----------
PRESS = ('- スタートで はじめる -', 'c')
JA = {
 '- Press Start -': PRESS,
 'Ludum Dare 38 Entry': ('Ludum Dare 38 の さくひん', None),
 'Commit counter: 45': ('にほんごばん (ひこうしき)', 'c', 9),   # 題の 画面の 行 9 へ うつす
 'You are a tiny frog trapped': ('きみは ちいさな せかいに', None),
 'in a tiny world.': ('とじこめられた ちいさな カエル。', None),
 'You remember a time where': ('むかしは せかいが とても', None),
 'your world was vast.': ('ひろかった ことを おぼえて いる。', None),
 'The pieces of that world': ('その せかいの かけらが', None),
 'are scattered around you.': ('まわりに ちらばって いる。', None),
 'Can you restore this world': ('せかいを もとの すがたに', None),
 'to its former glory?': ('もどせる かな?', None),
 'Your quest has ended': ('きみの たびは おわった。', None),
 'Would you like to give': ('もう いちど', None),
 '   it another try?': ('やって みる?', None),
 'Level Complete!': ('ステージ クリア!', 'c'),
 'Congratulations!': ('おめでとう!', 'c'),
 'You have completed Missing': ('ぜんぶの ステージを', None),
 'Worlds!': ('クリア しました!', None),
 'By your diligence, the pieces': ('きみが がんばった おかげで', None),
 'of your tiny world have come': ('ちいさな せかいの かけらが', None),
 'back together.': ('ひとつに もどりました。', None),
 'Your journey is now over.': ('これで たびは おしまい です。', None),
 'Thanks for playing!': ('あそんで くれて ありがとう!', 'c'),
 '- Paused -': ('- ポーズちゅう -', 'c'),
}
KEEP = {'- Missing Lands -', 'GAME OVER!', 'Built: Mon 04/24/2017  00:28', 'Build #44 (e58c7cf - master)'}

# ---------- かな (バンク 0) ----------
T0 = [t for t in range(0x60, 0x100) if t != 0xe0]
assert not any(d[C + 0x60 * 16:C + 0x100 * 16])
K0 = {}
def kana0(c):
    if c == ' ': return 0x20
    if ord(c) < 0x80: return ord(c)                  # 元の フォント
    if c not in K0:
        assert T0, 'バンク 0 の 空きタイルが 足りない'
        t = K0[c] = T0.pop(0); a = C + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)     # 元の 字と 同じ 色 1 (面 0)
    return (K0[c] + 0x20) & 0xff

# ---------- 文字列を 詰めなおす ----------
blob = bytearray(); pos = S0; TABLE = []
for c in sorted(calls, key=lambda c: c['s']):
    t = c['text']
    if t in KEEP: new, col, row = t, c['col'], c['row']
    else:
        v = JA[t]; new = v[0]; row = v[2] if len(v) > 2 else c['row']
        col = c['col'] if v[1] is None else (32 - len(new)) // 2
        TABLE.append((t, new))
    assert col + len(new) <= 30, (new, col)
    enc = bytes(kana0(ch) for ch in new); assert 0 not in enc
    if (row, col) != (c['row'], c['col']):
        assert c['ntlo'] is not None, ('列を かえられない', t)
        nt = 0x2000 + row * 32 + col
        B0[c['ntlo']] = nt & 0xff; B0[c['nthi']] = nt >> 8
    B0[c['slo']] = pos & 0xff; B0[c['shi']] = pos >> 8
    blob += enc + b'\0'; pos += len(enc) + 1
assert S0 + len(blob) <= S1, len(blob)
B0[S0 - 0x8000:S1 - 0x8000] = blob + bytes(S1 - S0 - len(blob))
d[P:P + 0x4000] = B0

# ---------- 遊ぶ 画面の 下 (HUD) ----------
C2 = C + 2 * 4096
HUD_FREE = [0x2a, 0x2b, 0x3a, 0x3b, 0xac, 0xad, 0xae, 0xaf, 0xbc, 0xbd, 0xbe, 0xbf, 0xea, 0xeb, 0xec, 0xed]   # 空いて いて どの マップでも 使わない
assert not any(any(d[C2 + t * 16:C2 + t * 16 + 16]) for t in HUD_FREE)
K2 = {}
def kana2(c):
    if c == ' ': return 0xf5                          # HUD_BLANK
    if c == ':': return 0xe4                          # HUD_COLON
    if c not in K2:
        t = K2[c] = HUD_FREE.pop(0); a = C2 + t * 16
        d[a:a + 8] = bytes(FONT[c]); d[a + 8:a + 16] = bytes(8)
    return K2[c]
def hud(old, new):
    pat = b''.join(bytes([0xa9, x, 0x20, 0x8d, 0xc5]) for x in old)     # lda #x / jsr vram_put
    i = d.find(pat, P, P + 0x4000); assert i > 0 and d.find(pat, i + 1, P + 0x4000) < 0
    assert len(new) == len(old)
    for k, ch in enumerate(new): d[i + k * 5 + 1] = kana2(ch)
hud([0xe1, 0xc5, 0xc1, 0xcc, 0xd4, 0xc8, 0xe4, 0xf5], 'たいりょく:  ')          # Health:
hud([0xe2, 0xcf, 0xd2, 0xcc, 0xc4, 0xf5, 0xe3, 0xc8, 0xd5, 0xce, 0xcb, 0xd3, 0xe4, 0xf5], 'せかいの かけら:     ')  # World Chunks:
TABLE += [('Health:', 'たいりょく:'), ('World Chunks:', 'せかいの かけら:')]

open(OUT, 'wb').write(d)
print('かな: 題 %d 字 (のこり %d) / 遊ぶ 画面 %d 字 (のこり %d) / 文字列 %d / %d バイト'
      % (len(K0), len(T0), len(K2), len(HUD_FREE), len(blob), S1 - S0))
if '-t' in sys.argv:
    for a, b in TABLE: print('| %s | %s |' % (a, b))
