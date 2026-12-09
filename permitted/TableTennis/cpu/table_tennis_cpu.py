# 8-Bit Table Tennis (Michael Billington、MIT) を 1 人で あそべる 「CPU たいせん」に する 改造 (非公式・しさく)。
# 元の ROM だけを 読む。作者への 確認中 (pending the author's confirmation)。
# usage: python3 table_tennis_cpu.py [out.nes]
#
# しくみ
#  - 元の ゲームは 2 人用。プレイヤー 2 (右の ラケット) を CPU が うごかす。
#  - ゲームの ループの 「jsr gamepad_poll_player2」($8212) を、PRG の 空き ($8790〜) に 置いた cpu_hook に 向ける。
#    cpu_hook は コントローラー 2 を 読んで、何も おされて いなければ CPU が ラケットを うごかす。
#    コントローラー 2 を 1 回でも おすと、その 試合は 人の 2 人用に もどる (題に もどると また CPU)。
#  - CPU は ボールの 高さを 少し 前の フレームの 値で 見て (おくれ)、きまった 速さまでしか うごけない。
#    ボールが 右へ 来て、ある x を こえてから 動きだす (はんのう)。ねらいにも 少し ずれを 入れる。
#    ボールが 左へ 行く 間は まん中へ もどる。CPU の サーブは 少し 待ってから A を おす。
#  - 強さは EASY / NORMAL / HARD の 3 つ。題の 画面の 「jsr gamepad_poll_player2」($81C5) を title_hook に 向け、
#    SELECT・上下・左右で えらぶ。題の 下に 「CPU: < NORMAL >」と 出す。「:」「<」「>」の 字は 空き タイル $5D〜$5F に 描く。
#  - それ以外 (ボールの 動き・点・11 点で おわり) は 元の まま。
import sys, os, hashlib, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'table_tennis.nes')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'table_tennis_cpu.nes'
d = bytearray(open(ROM, 'rb').read())
assert hashlib.md5(d).hexdigest() == 'be098f06a6f4e428b7bcc06b077a6922', '元の ROM が ちがう (v1.0 の もの)'
P, C = 16, 16 + 0x8000                        # NROM: PRG 32K、CHR 8K
off = lambda a: a - 0x8000 + P

# ---------- 強さ ----------
#            速さ (1/8 ドット/フレーム)  おくれ (フレーム)  はんのう x  ねらいの ずれ (±)
LEVELS = [('EASY',    8, 16,  96, 16),     # 1.0   ドット/フレーム
          ('NORMAL', 11, 12, 128, 16),     # 1.375
          ('HARD',   12,  8, 112, 16)]     # 1.5   (人は 3 ドット/フレーム、ボールは よこ 2・たて 1)
TUNE = os.environ.get('TT_TUNE')             # 調整用: "8,16,96,16/..." (ふだんは 使わない)
if TUNE:
    LEVELS = [(n,) + tuple(int(x) for x in t.split(',')) for n, t in zip(['EASY', 'NORMAL', 'HARD'], TUNE.split('/'))]

# ---------- 元の ROM の 場所 (table_tennis.s と 同じ 順の ZP) ----------
SYM = dict(
    nmt_len=0x03, pad1=0x0a, pad2=0x0b, p2y=0x10, ball_x=0x12, ball_y=0x13, state=0x16,
    nmt_update=0x0300, poll2=0x817f,
    # この 改造で つかう RAM ($0700〜、元は つかって いない)
    hist=0x0700, hidx=0x0720, human=0x0721, rnd=0x0722, acc=0x0723, err=0x0724, serve_t=0x0725,
    target=0x0726, step=0x0727, prev=0x0728, level=0x0729, cnt=0x072a, base=0x072b,
)
TITLE_CALL, GAME_CALL = 0x81c5, 0x8212        # jsr gamepad_poll_player2 (題 / ゲーム)
assert d[off(0x81c2):off(0x81c2) + 6] == bytes([0x20, 0x63, 0x81, 0x20, 0x7f, 0x81])
assert d[off(0x820f):off(0x820f) + 6] == bytes([0x20, 0x63, 0x81, 0x20, 0x7f, 0x81])
assert d[off(0x8216):off(0x8216) + 2] == bytes([0xa5, 0x16])    # lda ball_state
ORG = 0x8790
assert not any(d[off(ORG):off(0xfffa)])     # 空き

# ---------- 字 ----------
BG = C                                         # 背景の パターン表 ($0000〜)
def tile(c):
    if c == ' ': return 0x00
    if 'A' <= c <= 'Z': return 0x03 + ord(c) - 65
    if '0' <= c <= '9': return 0x20 + ord(c) - 48
    if c == '-': return 0x1d
    return {':': 0x5d, '<': 0x5e, '>': 0x5f}[c]
NEW = {0x5d: [0x00, 0x30, 0x30, 0x00, 0x00, 0x30, 0x30, 0x00],    # :   元の 字と 同じく 色 2 (2 まいめ) だけ
       0x5e: [0x0c, 0x18, 0x30, 0x60, 0x30, 0x18, 0x0c, 0x00],    # <
       0x5f: [0x60, 0x30, 0x18, 0x0c, 0x18, 0x30, 0x60, 0x00]}    # >
for t, g in NEW.items():
    a = BG + t * 16
    assert not any(d[a:a + 16]), 'タイル %02X は 空いて いない' % t
    d[a + 8:a + 16] = bytes(g)
ROW, COL = 23, 8                               # 題 (名前表 $2400) の 23 行め
TXT = ['CPU: <%s>' % n.center(8) for n, *_ in LEVELS]
assert all(len(s) == 15 for s in TXT)
TADR = 0x2400 + ROW * 32 + COL

# ---------- 小さな アセンブラ ----------
OPS = {  # 名前: {形: 命令}
 'lda': {'imm': 0xa9, 'zp': 0xa5, 'abs': 0xad, 'absx': 0xbd, 'absy': 0xb9},
 'ldx': {'imm': 0xa2, 'zp': 0xa6, 'abs': 0xae, 'absy': 0xbe},
 'ldy': {'imm': 0xa0, 'zp': 0xa4, 'abs': 0xac, 'absx': 0xbc},
 'sta': {'zp': 0x85, 'abs': 0x8d, 'absx': 0x9d, 'absy': 0x99},
 'stx': {'zp': 0x86, 'abs': 0x8e}, 'sty': {'zp': 0x84, 'abs': 0x8c},
 'adc': {'imm': 0x69, 'zp': 0x65, 'abs': 0x6d, 'absx': 0x7d, 'absy': 0x79},
 'sbc': {'imm': 0xe9, 'zp': 0xe5, 'abs': 0xed, 'absx': 0xfd},
 'and': {'imm': 0x29, 'zp': 0x25, 'abs': 0x2d, 'absx': 0x3d},
 'eor': {'imm': 0x49, 'zp': 0x45, 'abs': 0x4d},
 'ora': {'imm': 0x09, 'zp': 0x05, 'abs': 0x0d},
 'cmp': {'imm': 0xc9, 'zp': 0xc5, 'abs': 0xcd, 'absx': 0xdd, 'absy': 0xd9},
 'cpx': {'imm': 0xe0}, 'cpy': {'imm': 0xc0},
 'inc': {'abs': 0xee}, 'dec': {'abs': 0xce},
 'jsr': {'abs': 0x20}, 'jmp': {'abs': 0x4c},
}
IMP = dict(inx=0xe8, iny=0xc8, dex=0xca, dey=0x88, tax=0xaa, tay=0xa8, txa=0x8a, tya=0x98,
           clc=0x18, sec=0x38, asl=0x0a, lsr=0x4a, rts=0x60, pha=0x48, pla=0x68)
BR = dict(beq=0xf0, bne=0xd0, bcc=0x90, bcs=0xb0, bmi=0x30, bpl=0x10)

def asm(src, org):
    lines = [l.split(';')[0].strip() for l in src.splitlines()]
    lines = [l for l in lines if l]
    for pas in (0, 1):
        pc, out = org, bytearray()
        def val(s):
            s = s.strip()
            m = re.fullmatch(r'([<>]?)(.+?)([+-]\d+)?', s)
            lo_hi, name, add = m.group(1), m.group(2), int(m.group(3) or 0)
            if name.startswith('$'): v = int(name[1:], 16)
            elif name.isdigit(): v = int(name)
            elif name in SYM: v = SYM[name]
            elif name in LAB: v = LAB[name]
            else:
                assert pas == 0, '知らない 名前 ' + name
                v = 0x8000
            v += add
            return v & 255 if lo_hi == '<' else v >> 8 if lo_hi == '>' else v
        for l in lines:
            m = re.match(r'(\w+):\s*', l)
            if m: LAB[m.group(1)] = pc; l = l[m.end():]
            if not l: continue
            if l.startswith('.byte'):
                b = bytes(val(x) & 255 for x in l[5:].split(',')); out += b; pc += len(b); continue
            op, _, arg = l.partition(' '); arg = arg.strip()
            if op in IMP: b = bytes([IMP[op]])
            elif op in BR:
                r = val(arg) - (pc + 2) if pas else 0
                assert -128 <= r <= 127, l
                b = bytes([BR[op], r & 255])
            elif arg.startswith('#'): b = bytes([OPS[op]['imm'], val(arg[1:]) & 255])
            else:
                ix = ''
                if arg.lower().endswith(',x'): ix, arg = 'x', arg[:-2]
                elif arg.lower().endswith(',y'): ix, arg = 'y', arg[:-2]
                v = val(arg)
                if not ix and arg in SYM and SYM[arg] < 256: b = bytes([OPS[op]['zp'], v])
                else: b = bytes([OPS[op]['abs' + ix], v & 255, v >> 8])
            out += b; pc += len(b)
    return out
LAB = {}

SRC = '''
; ---- 題の 画面: 強さを えらんで 「CPU: < NORMAL >」を 書く ----
title_hook:
  jsr poll2
  lda #0
  sta human            ; 次の 試合は また CPU
  jsr random
  lda prev             ; いま おされた ボタン = pad1 & ~prev
  eor #$ff
  and pad1
  tay
  lda pad1
  sta prev
  lda level            ; level は 0=NORMAL 1=HARD 2=EASY (RAM が 0 で はじまるので)
  eor #1
  tax                  ; x = 0 EASY / 1 NORMAL / 2 HARD
  tya
  and #$a4             ; SELECT / 下 / 右 → つぎ
  beq t_noinc
  inx
  cpx #3
  bne t_noinc
  ldx #0
t_noinc:
  tya
  and #$50             ; 上 / 左 → まえ
  beq t_nodec
  dex
  bpl t_nodec
  ldx #2
t_nodec:
  txa
  eor #1
  sta level
  lda txt_ofs,x
  sta base
  ldx nmt_len
  lda #0
  sta cnt
t_loop:
  lda #>TADR
  sta nmt_update,x
  inx
  lda cnt
  clc
  adc #<TADR
  sta nmt_update,x
  inx
  lda cnt
  clc
  adc base
  tay
  lda txt,y
  sta nmt_update,x
  inx
  inc cnt
  lda cnt
  cmp #15
  bne t_loop
  stx nmt_len
  rts

; ---- 8 ビットの 乱数 ----
random:
  lda rnd
  bne r_ok
  lda #$5a
r_ok:
  asl
  bcc r_done
  eor #$1d
r_done:
  sta rnd
  rts

; ---- ゲーム: コントローラー 2 が 何も して いなければ CPU が うごかす ----
cpu_hook:
  jsr poll2
  lda pad1
  sta prev
  lda pad2
  beq c_idle
  sta human            ; 人が おした → この 試合は 人の 2 人用
c_idle:
  lda human
  beq c_cpu
  rts
c_cpu:
  ldx hidx             ; ボールの 高さを 32 フレーム ぶん おぼえる
  inx
  txa
  and #31
  sta hidx
  tax
  lda ball_y
  sta hist,x
  jsr random
  lda level
  eor #1
  tax                  ; x = 強さ
  lda state
  and #$18             ; GAME_OVER / BALL_OUT
  beq c_live
  rts
c_live:
  lda state
  and #$04             ; BALL_SERVE
  beq c_play
  lda #0
  sta acc
  lda state
  and #$01             ; BALL_LEFT = CPU の サーブ
  beq c_center
  inc serve_t
  lda serve_t
  cmp #50
  bcc c_center
  lda #0
  sta serve_t
  lda #$01             ; A を おす
  sta pad2
  jmp c_center
c_play:
  lda #0
  sta serve_t
  lda state
  and #$01
  beq c_toward
  jsr random           ; ボールが 左へ: つぎの ねらいの ずれを きめて まん中へ
  and err_mask,x
  sec
  sbc err_half,x
  sta err
c_center:
  lda #110
  sta target
  jmp c_move
c_toward:
  lda ball_x
  cmp react_x,x
  bcs c_see
  rts                  ; まだ 反応 しない
c_see:
  lda hidx             ; おくれた ボールの 高さ
  sec
  sbc lag,x
  and #31
  tay
  lda hist,y
  sec
  sbc #12              ; ラケット (32) の まん中に ボール (8) の まん中
  clc
  adc err
  cmp #224             ; 0 より 下に まわった
  bcc c_c1
  lda #31
c_c1:
  cmp #31
  bcs c_c2
  lda #31
c_c2:
  cmp #191
  bcc c_c3
  lda #191
c_c3:
  sta target
c_move:
  lda acc              ; この フレームに 動ける ドット = (acc + 速さ) / 8
  clc
  adc speed,x
  tay
  and #7
  sta acc
  tya
  lsr
  lsr
  lsr
  sta step
  lda p2y
  cmp target
  beq m_done
  bcc m_down
  sec                  ; 上へ
  sbc target
  cmp step
  bcs m_up
  sta step
m_up:
  lda p2y
  sec
  sbc step
  sta p2y
  rts
m_down:
  lda target
  sec
  sbc p2y
  cmp step
  bcs m_dn
  sta step
m_dn:
  lda p2y
  clc
  adc step
  sta p2y
m_done:
  rts

speed:    .byte %s
lag:      .byte %s
react_x:  .byte %s
err_mask: .byte %s
err_half: .byte %s
txt_ofs:  .byte 0, 15, 30
txt:
%s
''' % tuple([', '.join(str(l[i]) for l in LEVELS) for i in (1, 2, 3)] +
            [', '.join(str(l[4] * 2 - 1) for l in LEVELS), ', '.join(str(l[4]) for l in LEVELS)] +
            ['\n'.join('.byte ' + ', '.join(str(tile(c)) for c in s) for s in TXT)])
SYM['TADR'] = TADR
for n, s, l, r, e in LEVELS:
    assert e in (1, 2, 4, 8, 16, 32) and 1 <= l <= 31 and 1 <= s <= 31   # ずれ ±32 まで なら 0 より 下は 1 回 まわるだけ
code = asm(SRC, ORG)
assert ORG + len(code) < 0xfffa
d[off(ORG):off(ORG) + len(code)] = code
d[off(TITLE_CALL) + 1:off(TITLE_CALL) + 3] = LAB['title_hook'].to_bytes(2, 'little')
d[off(GAME_CALL) + 1:off(GAME_CALL) + 3] = LAB['cpu_hook'].to_bytes(2, 'little')

open(OUT, 'wb').write(d)
print('題の 呼び出し $%04X → title_hook $%04X' % (TITLE_CALL, LAB['title_hook']))
print('ゲームの 呼び出し $%04X → cpu_hook $%04X' % (GAME_CALL, LAB['cpu_hook']))
print('追加 コード・表 $%04X〜$%04X (%d バイト)、RAM $0700〜$%04X、字 タイル $5D〜$5F (: < >)' % (ORG, ORG + len(code) - 1, len(code), max(v for v in SYM.values() if 0x700 <= v < 0x800)))
for n, s, l, r, e in LEVELS:
    print('  %-6s 速さ %.3f ドット/フレーム  おくれ %2d フレーム  はんのう x>=%3d  ずれ %+d〜%+d' % (n, s / 8, l, r, -e, e - 1))
print('md5', hashlib.md5(d).hexdigest())
