# The Wolf Spirit (Valdir Salgueiro) の 会話を 日本語に する (非公式)。元の ROM だけを 読む。
# 作者からは メールで 翻訳の 許可を もらった (2026-12-12)。 usage: python3 wolfspirit_ja.py [out.nes]
#
# しくみ (UNROM、64K → 128K。バンク 0〜2 と 固定バンクは 元の まま、あいた バンク 3 に かなを 置く)
#  - 会話の 字は 38 枚 (0-9 A-Z . !)。ふつうの 面は タイル $DA〜、面 9 は $51〜 に ある
#  - 面の じゅんびの おわり ($FACF、画面は 消えて いる) で、その 38 枚を かなに 書きかえる
#    会話の 番号 ($6D) が 0・1 なら 組 A、2 より 上 (面 9) なら 組 B
#  - 文は「0〜9 A〜Z . !」の 記号で 書く (元の 表示の 計算を そのまま 使う)。@ は 改行
import sys, os, json, hashlib
H = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(H, '..', 'original', 'wolfspirit.nes'), 'rb').read()
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, 'wolfspirit_ja.nes')
assert hashlib.md5(src).hexdigest() == 'adad1e177f789113d0bf3e20069d3b0b', '元の ROM が ちがう'
FONT = json.load(open(os.path.join(H, 'kana8.json'), encoding='utf-8'))
p = bytearray(src[16:]); F = 0xC000          # 固定バンクは 0xC000〜 (64K の 中の 位置と 番地が 同じ)
TEXT = [
 # 0 ゴリラの 精霊 / 1 ワシの 精霊 (A)
 ['わしの せいれいが なおしかたを', 'しって いるらしい。', 'がんこな やつだ。いどんで みろ!'],
 ['ここまで くるとは ゆうきが あるな。', 'なおしかたと わるい せいれいを', 'さがす てつだいを しよう。'],
 # 2 さいご / 3〜6 集めた たましいの 数 (B)
 ['ついに あえたな ちいさな おおかみ!', 'ざんねんだが これは', 'たいけんばんだ。'],
 ['たましいは 5こ みまんだ。', 'はなしに ならないな。'],
 ['たましいは 10こ みまんだ。', 'わるくない。'],
 ['たましいは 15こ みまんだ。', 'もう 1かい!'],
 ['たましい 15こ あつめたな!', 'すばらしい!', 'たたかいが たのしみだ!'],
]
CODE = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ.!'
def glyphs(ms):
    s = []
    for m in ms:
        for c in ''.join(m):
            if c != ' ' and c not in s: s.append(c)
    assert len(s) <= 38, (len(s), ''.join(s)); return s
SETS = [glyphs(TEXT[:2]), glyphs(TEXT[2:])]
# --- 文 ($D260〜$D470 の 元の 英文の 場所) と 番地の 表 ($C6C8) ---
assert p[0xD260:0xD264] == b'I HA' and p[0xC6C8:0xC6CA] == b'\x60\xd2'
END = p.index(b'TO OUR BATTLE!@\0') + 16
a = 0xD260; p[a:END] = bytes(END - a)
for i, m in enumerate(TEXT):
    s = SETS[i >= 2]
    for l in m: assert len(l) <= 22, l
    b = '@@'.join(''.join(' ' if c == ' ' else CODE[s.index(c)] for c in l) for l in m).encode() + b'@\0'
    assert a + len(b) <= END
    p[a:a + len(b)] = b; p[0xC6C8 + i * 2:0xC6CA + i * 2] = bytes([a & 255, a >> 8]); a += len(b)
# --- かな (新しい バンク 3、$8000 = 組 A、$8200 = 組 B、1 枚 8 バイト) 地は 色 3、字は 色 1 ---
bank3 = bytearray(0x4000)
for k, s in enumerate(SETS):
    for j, c in enumerate(s): bank3[k * 0x200 + j * 8:k * 0x200 + j * 8 + 8] = bytes(255 - x for x in FONT[c])
# --- かなを 入れる プログラム ($FFA6〜 の あき)。バンクは 元の $C182 で かえる ---
HOOK = 0xFFA6; assert not any(p[HOOK:0xFFFA])
assert p[0xFACB:0xFAD2] == bytes.fromhex('a200a91820c1fe')     # LDX #0 / LDA #$18 / JSR $FEC1 (srand)
code = bytes.fromhex(
 '20c1fe' 'a903' '2082c1'                      # JSR $FEC1、バンク 3
 'a90d' 'a2a0' 'a490' 'c009' 'd004' 'a905' 'a210'  # 書く 先 $0DA0、面 9 なら $0510
 '8d0620' '8e0620'
 'a080' 'a56d' 'c902' '9002' 'a082' '843f'     # 組 A = $8000、組 B = $8200
 'a000' '843e' 'a926' '8540'                   # 38 枚
 'a9ff' 'a208' '8d0720' 'ca' 'd0fa'            # 面 0 は ぜんぶ 1
 'a208' 'b13e' '8d0720' 'c8' 'd002' 'e63f' 'ca' 'd0f3'  # 面 1 に 字
 'c640' 'd0e3' 'a900' '4c82c1')                # くり返し、バンク 0 に もどす
assert HOOK + len(code) <= 0xFFFA, len(code)
p[HOOK:HOOK + len(code)] = code
p[0xFACF:0xFAD2] = bytes([0x20, HOOK & 255, HOOK >> 8])
head = bytearray(src[:16]); head[4] = 8
out = bytes(head) + bytes(p[:0xC000]) + bytes(bank3) + bytes(0xC000) + bytes(p[0xC000:])
assert len(out) == 16 + 0x20000
open(OUT, 'wb').write(out); print(OUT, hashlib.md5(out).hexdigest(), [len(s) for s in SETS], 'code', len(code), 'text', a - 0xD260)
