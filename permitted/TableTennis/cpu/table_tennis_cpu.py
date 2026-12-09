# 8-Bit Table Tennis (Michael Billington、MIT) を 1 人で あそべる 「CPU たいせん」に する 改造 (非公式・しさく)。
# 元の ROM だけを 読む。作者への 確認中 (pending the author's confirmation)。
# usage: python3 table_tennis_cpu.py [out.nes]
#
# しくみ
#  - 元の ゲームは 2 人用。プレイヤー 2 (右の ラケット) を CPU が うごかす。
#  - ゲームの ループの 「jsr gamepad_poll_player2」($8212) を、PRG の 空き ($87A0〜) に 置いた cpu_hook に 向ける。
#    cpu_hook は コントローラー 2 を 読んで、何も おされて いなければ CPU が ラケットを うごかす。
#    コントローラー 2 を 1 回でも おすと、その 試合は 人の 2 人用に もどる (題に もどると また CPU)。
#  - CPU は ボールの 高さを 少し 前の フレームの 値で 見て (おくれ)、きまった 速さまでしか うごけない。
#    ボールが 右へ 来て、ある x を こえてから 動きだす (はんのう)。ねらいにも 少し ずれを 入れる。
#    ボールが 左へ 行く 間は まん中へ もどる。CPU の サーブは 少し 待ってから A を おす。
#  - 題の 画面で CPU EASY / CPU NORMAL / CPU HARD / 2 PLAYERS (元の 2 人用) の 4 つから えらぶ。はじめは CPU NORMAL。
#    題の 「jsr gamepad_poll_player2」($81C5) を title_hook に 向け、SELECT・上下・左右で えらぶ。
#    題の 下に 「VS: < CPU NORMAL >」と 出す。「:」「<」「>」の 字は 空き タイル $5D〜$5F に 描く。
#  - 2 PLAYERS では CPU は 何も しない (コントローラー 2 を 読むだけ。元と 同じ)。
#  - ゲームの 上の 帯の 右の 名前は、CPU が うごかす 間は 「CPU」、2 人用と 人に かわった あとは 元の 「PLAYER 2」。
#  - それ以外 (ボールの 動き・点・11 点で おわり) は 元の まま。
#  - タッチ (8BIT-HUB の 仮想の 部品 $4018〜$401E、2026-12-09): 試合が はじまると 画面の 固定を たのむ (CPU は touch.lock(1)、2 PLAYERS は touch.lock(2))、
#    題に もどると touch.lock(0)。指の ある がわの ラケットが 指の 高さへ ふつうの 速さで 動く (上下を おした のと 同じ)、タップで A。
#    CPU の ときは 右の 指は 見ない。題では タップで START、指を 上下に なぞると えらぶ。
#    部品の ない ゲーム機では 書いても 何も おきない。読んだ 値が 一度も -1 ($FFFF) に ならない うちは 指なし と みなす (0 や でたらめな 値で 動かない)。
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
          ('HARD',   24,  3,   0, 16)]     # 3.0   (人と 同じ。ボールは よこ 2・たて 1)
# HARD は 先よみ: ボールが CPU へ 向かって 「おくれ」 フレームめに、かべの はね返りも 入れて 右はしに 来る 高さを 計算し、
# そこへ すぐ 動いて 待つ (はんのう x は つかわない)。ねらいの ずれは PRED_ERR から えらぶ (32 の うち 3 つは 外れる 大きさ)
PRED = [0, 0, 1]
PRED_ERR = [0, 4, -4, 8, -8, 12, -12, 2, -2, 6, -6, 10, -10, 14, -14, 0,
            3, -3, 7, -7, 11, -11, 5, -5, 9, -9, 1, -1, 16, -16, 26, -30]   # ±20 を こえると とどかない
TUNE = os.environ.get('TT_TUNE')             # 調整用: "8,16,96,16/..." (ふだんは 使わない)
if TUNE:
    LEVELS = [(n,) + tuple(int(x) for x in t.split(',')) for n, t in zip(['EASY', 'NORMAL', 'HARD'], TUNE.split('/'))]

# ---------- 元の ROM の 場所 (table_tennis.s と 同じ 順の ZP) ----------
SYM = dict(
    nmt_len=0x03, pad1=0x0a, pad2=0x0b, p2y=0x10, ball_x=0x12, ball_y=0x13, state=0x16,
    nmt_update=0x0300, poll2=0x817f,
    # この 改造で つかう RAM ($0700〜、元は つかって いない)
    hist=0x0700, hidx=0x0720, human=0x0721, rnd=0x0722, acc=0x0723, err=0x0724, serve_t=0x0725, tcount=0x073c, sx=0x073d, sy=0x073e, sup=0x073f,
    target=0x0726, step=0x0727, prev=0x0728, level=0x0729, cnt=0x072a, base=0x072b,
)
TITLE_CALL, GAME_CALL = 0x81c5, 0x8212        # jsr gamepad_poll_player2 (題 / ゲーム)
assert d[off(0x81c2):off(0x81c2) + 6] == bytes([0x20, 0x63, 0x81, 0x20, 0x7f, 0x81])
assert d[off(0x820f):off(0x820f) + 6] == bytes([0x20, 0x63, 0x81, 0x20, 0x7f, 0x81])
assert d[off(0x8216):off(0x8216) + 2] == bytes([0xa5, 0x16])    # lda ball_state
ORG = 0x87a0                                   # 元の 題の 表 (start_screen_tiles_2) は $8790 まで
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
ROW, COL = 23, 7                               # 題 (名前表 $2400) の 23 行め
TXT = ['VS: <%s>' % s.center(12) for s in ['CPU ' + n for n, *_ in LEVELS] + ['2 PLAYERS']]
TW = len(TXT[0])                               # 18 字
assert all(len(s) == TW for s in TXT) and COL + TW <= 32
TADR = 0x2400 + ROW * 32 + COL
HADR = 0x2000 + 1 * 32 + 24                    # ゲームの 上の 帯、元の 「PLAYER 2」 (1 行め 24〜31 列)
HDR = ['     CPU', 'PLAYER 2']                 # CPU は 右 そろえ (右はしは 元と 同じ 31 列)、のこりは 空白で 消す
assert all(len(h) == 8 for h in HDR) and bytes(tile(c) for c in HDR[1]) in d[P:C]   # 元の player2_name_default と 同じ 字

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
  jsr snd_title        ; 題: BGM は とめる (効果音は 鳴りおわるまで)
  jsr random
  jsr title_touch      ; タッチ: 上下に なぞると tt_bits、タップで tt_start
  lda prev             ; いま おされた ボタン = pad1 & ~prev
  eor #$ff
  and pad1
  ora tt_bits          ; なぞった ぶんも 上・下を おした ことに
  tay
  lda pad1
  sta prev
  lda level            ; level = x xor 1 (RAM が 0 で はじまるので、はじめは NORMAL)
  eor #1
  tax                  ; x = 0 EASY / 1 NORMAL / 2 HARD / 3 2 PLAYERS
  tya
  and #$a4             ; SELECT / 下 / 右 → つぎ
  beq t_noinc
  inx
  cpx #4
  bne t_noinc
  ldx #0
t_noinc:
  tya
  and #$50             ; 上 / 左 → まえ
  beq t_nodec
  dex
  bpl t_nodec
  ldx #3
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
  cmp #TW
  bne t_loop
  stx nmt_len
  lda tt_start         ; タップ = START
  beq t_nost
  lda pad1
  ora #$08
  sta pad1
t_nost:
  lda pad1             ; START で 試合が はじまる: 画面の 固定を たのむ (CPU は 1 人用、2 PLAYERS は 左右 2 人用)
  and #$08
  beq t_lock0
  lda #2               ; 題に もどった とき、さわった ままの 指は はなすまで 見ない
  sta tt_down
  lda level
  cmp #2
  beq t_lock2
  lda #1
  jmp set_lock
t_lock2:
  lda #2
  jmp set_lock
t_lock0:
  lda #0               ; 題では 固定しない
  jmp set_lock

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
  jsr snd_game         ; 音 (どの モードでも)
  lda pad1
  sta prev
  lda pad2
  beq c_idle
  sta human            ; 人が おした → この 試合は 人の 2 人用
c_idle:
  jsr game_touch       ; タッチ: 指の 高さへ 上下、タップで A
  jsr header
  lda level
  cmp #2               ; 2 PLAYERS (x=3): CPU は 何も しない
  bne c_vs
  rts
c_vs:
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
  lda #0
  sta tcount           ; 先よみ: ボールが 向かって きてからの フレーム
  lda #110
  sta target
  jmp c_move
c_toward:
  lda predict,x
  beq c_follow
  lda tcount           ; 先よみ (HARD)
  cmp lag,x
  beq c_pred           ; おくれ フレームめ: 計算する
  bcs c_go             ; もう きめた: そこへ 動く
  inc tcount
  rts
c_go:
  jmp c_move
c_pred:
  inc tcount
  jsr predict_y        ; a = 右はしで の ボールの 高さ
  sec
  sbc #12
  cmp #192
  bcc c_p1
  lda #191
c_p1:
  sta sx
  jsr random
  and #31
  tay
  lda sx
  clc
  adc pred_err,y
  jmp c_clamp
c_follow:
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
c_clamp:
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

; ---- 上の 帯の 右の 名前: CPU が うごかす 間は 「     CPU」、2 人用と 人に かわった あとは 「PLAYER 2」 ----
header:
  ldy #0
  lda level
  cmp #2               ; 2 PLAYERS
  beq h_p2
  lda human
  beq h_go
h_p2:
  ldy #8
h_go:
  sty base
  ldx nmt_len
  lda #0
  sta cnt
h_loop:
  lda #>HADR
  sta nmt_update,x
  inx
  lda cnt
  clc
  adc #<HADR
  sta nmt_update,x
  inx
  lda cnt
  clc
  adc base
  tay
  lda hdr_txt,y
  sta nmt_update,x
  inx
  inc cnt
  lda cnt
  cmp #8
  bne h_loop
  stx nmt_len
  rts

speed:    .byte %s
lag:      .byte %s
react_x:  .byte %s
err_mask: .byte %s
err_half: .byte %s
predict:  .byte PRED0, PRED1, PRED2
pred_err:
.byte PERR

; ---- ボールが 右はし (x >= 241) に 来た ときの 高さを 先よみ (元の ball_up/down/right_physics と 同じ 計算) ----
predict_y:
  lda ball_x
  sta sx
  lda ball_y
  sta sy
  lda state
  and #$02             ; BALL_UP
  sta sup
p_loop:
  lda sup
  beq p_down
  dec sy
  lda sy
  cmp #32
  bcs p_x
  lda #32
  sta sy
  lda #0
  sta sup
  jmp p_x
p_down:
  inc sy
  lda sy
  cmp #216
  bcc p_x
  lda #216
  sta sy
  lda #2
  sta sup
p_x:
  lda sx
  clc
  adc #2
  sta sx
  bcs p_hit
  cmp #241
  bcc p_loop
p_hit:
  lda sy
  rts
txt_ofs:  .byte 0, TW, TW2, TW3
hdr_txt:
%s
txt:
%s
''' % tuple([', '.join(str(l[i]) for l in LEVELS) for i in (1, 2, 3)] +
            [', '.join(str(l[4] * 2 - 1) for l in LEVELS), ', '.join(str(l[4]) for l in LEVELS)] +
            ['.byte ' + ', '.join(str(tile(c)) for c in ''.join(HDR))] +
            ['\n'.join('.byte ' + ', '.join(str(tile(c)) for c in s) for s in TXT)])
# ---------- 音 ----------
# 元の ゲームは 音が ない ($4015 = 0 の まま)。ここで 効果音と BGM を 足す。
#  - BGM: グリーグ 「山の 魔王の 宮殿にて」 (ペール・ギュント、1875 年、パブリックドメイン)。
#    メロディは 矩形波 1、ベースは 三角波。8 分音符 1 つ = TEMPO フレーム、16 小節で 1 回り
#  - 効果音: ラケットに 当たると 矩形波 2 で 「ポッ」、上下の かべで ノイズの 「チッ」、
#    点が 入ると 矩形波 2 の 3 音 (プレイヤー 1 は 上がる、右は 下がる)。BGM の 音は とめない
#  - BGM は ゲームの 間 (ゲームオーバーまで) 鳴らす。題では とめて、つぎの 試合は はじめから
SYM.update(snd_on=0x0730, snd_step=0x0731, snd_timer=0x0732, snd_age=0x0733, snd_rest=0x0734,
           snd_se=0x0735, snd_sehi=0x0736, snd_nz=0x0737, snd_pst=0x0738, snd_ps1=0x0739, snd_ps2=0x073a, snd_tmp=0x073b,
           p1score=0x17, p2score=0x18)
TEMPO = 7
NOTE = {'C': 0, 'C#': 1, 'D': 2, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'G': 7, 'G#': 8, 'A': 9, 'A#': 10, 'B': 11}
def midi(n): return 12 * (int(n[-1]) + 1) + NOTE[n[:-1]]
def bars(txt):                     # '-' = のばす、'.' = 休み
    o = []
    for w in txt.split():
        o.append(0 if w == '-' else 1 if w == '.' else midi(w))
    assert len(o) % 8 == 0
    return o
A1, A2 = 'B4 C#5 D5 E5 F#5 D5 F#5 -', 'F5 C#5 F5 - E5 C5 E5 -'
A3, A4 = 'B4 C#5 D5 E5 F#5 D5 F#5 B5', 'A5 F#5 D5 F#5 A5 - - -'
B1, B2 = 'F#5 G#5 A#5 B5 C#6 A#5 C#6 -', 'D6 A#5 D6 - C#6 A#5 C#6 -'
B4_ = 'D6 A#5 D6 - C#6 - - -'
A = ' '.join([A1, A2, A3, A4]); B = ' '.join([B1, B2, B1, B4_])
MEL = bars(' '.join([A, A, B, A]))
def bq(*ns): return ' '.join(n + ' -' for n in ns)      # 4 分音符の ベース
BA = ' '.join([bq('B2', 'F#2', 'B2', 'F#2'), bq('C#3', 'G#2', 'C3', 'G2'), bq('B2', 'F#2', 'B2', 'F#2'), bq('D3', 'A2', 'D3', 'A2')])
BB = ' '.join([bq('F#2', 'C#3', 'F#2', 'C#3'), bq('D3', 'A#2', 'C#3', 'G#2'), bq('F#2', 'C#3', 'F#2', 'C#3'), bq('D3', 'A#2', 'F#2', 'C#3')])
BAS = bars(' '.join([BA, BA, BB, BA]))
assert len(MEL) == len(BAS) == 128
CPU_HZ = 1789773
freq = lambda m: 440 * 2 ** ((m - 69) / 12)
pul = lambda m: round(CPU_HZ / (16 * freq(m))) - 1
tri = lambda m: round(CPU_HZ / (32 * freq(m))) - 1
assert all(8 <= pul(m) < 2048 for m in MEL if m > 1) and all(tri(m) < 2048 for m in BAS if m > 1)
VOL = [10, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 4, 3, 3, 3]          # メロディの 音の 大きさ (音が 出てからの フレームごと)
# 効果音 (矩形波 2): 1 フレームごとに ($4004, 音の 高さ)。$B0 = デューティ 50%・音量 そのまま
def pf(hz): return round(CPU_HZ / (16 * hz)) - 1
SE = {'pok': [(0xb0 | v, pf(hz)) for v, hz in [(15, 1100), (12, 1000), (8, 940), (5, 900), (2, 880)]],
      'up':  [(0xb0 | v, pul(m)) for m, vs in [(84, [11, 9, 7]), (88, [11, 9, 7]), (91, [11, 10, 9, 8, 6, 4, 2])] for v in vs],
      'down': [(0x70 | v, pul(m)) for m, vs in [(79, [11, 9, 7]), (76, [11, 9, 7]), (72, [11, 10, 9, 8, 6, 4, 2])] for v in vs]}
SE_TAB = bytearray([0]); SE_AT = {}
for k, fr in SE.items():
    SE_AT[k] = len(SE_TAB)
    for c, per in fr: SE_TAB += bytes([c, per & 255, per >> 8])
    SE_TAB += b'\0'
NZ_TAB = bytes([0, 0x38, 0x02, 0x35, 0x03, 0x32, 0x04, 0x00])     # ノイズ: ($400C, $400E) × 3 フレーム
assert len(SE_TAB) < 256
SYM.update(SE_POK=SE_AT['pok'], SE_UP=SE_AT['up'], SE_DOWN=SE_AT['down'], NSTEP=len(MEL), TEMPO=TEMPO)
tbl = lambda b: '\n'.join('.byte ' + ', '.join(str(x) for x in b[i:i + 16]) for i in range(0, len(b), 16))
SND_SRC = """
; ---- 音: ゲームの 毎 フレーム ----
snd_game:
  lda state            ; かわった ビット
  eor snd_pst
  sta snd_tmp
  lda state
  ora snd_pst
  and #$1c             ; サーブ待ち・アウト・ゲームオーバーの 前後は はね返りの 音なし
  bne e_score
  lda snd_tmp
  and #$01             ; 左右が かわった = ラケットに 当たった
  beq e_wall
  ldx #SE_POK
  jsr se_start
e_wall:
  lda snd_tmp
  and #$02             ; 上下が かわった = かべ
  beq e_score
  lda #1
  sta snd_nz
e_score:
  lda state
  sta snd_pst
  lda p1score
  cmp snd_ps1
  beq e_s2
  sta snd_ps1
  cmp #0
  beq e_s2             ; 0 に もどった (ゲームオーバーの あと) は 音なし
  ldx #SE_UP
  jsr se_start
e_s2:
  lda p2score
  cmp snd_ps2
  beq e_bgm
  sta snd_ps2
  cmp #0
  beq e_bgm
  ldx #SE_DOWN
  jsr se_start
e_bgm:
  lda state
  and #$10             ; ゲームオーバーで BGM を とめる
  bne snd_off
  lda #1
  sta snd_on
  jmp snd_tick
se_start:
  stx snd_se
  lda #$ff
  sta snd_sehi
  rts

; ---- 音: 題の 毎 フレーム ----
snd_title:
  lda state
  sta snd_pst
snd_off:
  lda #0
  sta snd_on
  sta snd_step
  sta snd_timer

snd_tick:
  lda #$08
  sta $4001            ; スイープ なし
  sta $4005
  lda snd_on
  bne b_on
  lda #$0a             ; 矩形波 1・三角波 を とめる
  sta $4015
  jmp s_se
b_on:
  lda #$0f
  sta $4015
  lda snd_timer
  bne b_vol
  ldx snd_step         ; つぎの 8 分音符
  lda mel,x
  beq b_bass
  cmp #1
  bne b_note
  sta snd_rest
  jmp b_bass
b_note:
  tay
  lda plo,y
  sta $4002
  lda phi,y
  ora #$08
  sta $4003
  lda #0
  sta snd_age
  sta snd_rest
b_bass:
  lda bas,x
  beq b_adv
  tay
  lda #$18             ; 三角波は 短く (24/240 秒)
  sta $4008
  lda tlo,y
  sta $400a
  lda thi,y
  ora #$08
  sta $400b
b_adv:
  inx
  cpx #NSTEP
  bne b_st
  ldx #0
b_st:
  stx snd_step
  lda #TEMPO
  sta snd_timer
b_vol:
  dec snd_timer
  lda snd_rest
  bne b_mute
  ldy snd_age
  lda voltab,y
  ora #$70             ; デューティ 25%・音量 そのまま
  sta $4000
  cpy #15
  bcs s_se
  iny
  sty snd_age
  jmp s_se
b_mute:
  lda #$30
  sta $4000
s_se:
  ldx snd_se           ; 効果音 (矩形波 2)
  beq s_nz
  lda se_tab,x
  beq s_seend
  sta $4004
  lda se_tab+1,x
  sta $4006
  lda se_tab+2,x
  cmp snd_sehi
  beq s_senx
  sta snd_sehi
  ora #$08
  sta $4007
s_senx:
  inx
  inx
  inx
  stx snd_se
  jmp s_nz
s_seend:
  lda #$30
  sta $4004
  lda #0
  sta snd_se
s_nz:
  ldx snd_nz           ; ノイズ
  beq s_done
  lda nz_tab,x
  beq s_nzend
  sta $400c
  lda nz_tab+1,x
  sta $400e
  lda #$08
  sta $400f
  inx
  inx
  stx snd_nz
  rts
s_nzend:
  lda #$30
  sta $400c
  lda #0
  sta snd_nz
s_done:
  rts

voltab:
""" + tbl(VOL) + """
mel:
""" + tbl(MEL) + """
bas:
""" + tbl(BAS) + """
plo:
""" + tbl([pul(m) & 255 if m > 1 else 0 for m in range(96)]) + """
phi:
""" + tbl([pul(m) >> 8 if m > 1 else 0 for m in range(96)]) + """
tlo:
""" + tbl([tri(m) & 255 if m > 1 else 0 for m in range(96)]) + """
thi:
""" + tbl([tri(m) >> 8 if m > 1 else 0 for m in range(96)]) + """
se_tab:
""" + tbl(SE_TAB) + """
nz_tab:
""" + tbl(NZ_TAB) + """
snd_end:
"""
TOUCH = r'''
; ---- タッチ (8BIT-HUB の 仮想の 部品。$4018・$4019 に 引数、$401C に 命令、答えは $401D・$401E) ----
;  25 画面の 固定 (0 しない・1 1 人用・2 2 人用)、27・28 左・右 半分の 指の y (0〜239、いなければ -1 = $FFFF)、29・30 左・右 を さわった 回数
;  部品の ない ゲーム機 (ほかの エミュレータ・本物) では 書いても 何も おきず、読むと 0 や でたらめな 値。
;  一度 -1 ($FFFF) が 返る までは 部品が ない もの と して、指も タップも 見ない。0〜239 で ない 値も 「指なし」
touch_y:               ; a = 命令 (27/28) → a = y か $FF (なし)
  sta $401C
  lda $401E
  cmp #$ff
  bne ty_hi
  lda $401D
  cmp #$ff
  bne ty_none
  sta tl_ok            ; -1 が 返った: 部品が ある
  rts
ty_hi:
  cmp #0
  bne ty_none
  lda tl_ok
  beq ty_none
  lda $401D
  cmp #240
  bcs ty_none
  rts
ty_none:
  lda #$ff
  rts

touch_tap:             ; a = 命令 (29/30) → a = さわった 回数
  sta $401C
  lda tl_ok
  beq tp_zero
  lda $401E
  bne tp_zero
  lda $401D
  rts
tp_zero:
  lda #0
  rts

set_lock:              ; a = 0/1/2。かわった ときだけ 書く
  cmp tl_lock
  beq sl_done
  sta tl_lock
  sta $4018
  lda #0
  sta $4019
  lda #25
  sta $401C
sl_done:
  rts

; ---- 題: 指を 上下に なぞる (24 ドット ごと) と えらぶ、動かさずに はなすと START ----
title_touch:
  lda #0
  sta tt_bits
  sta tt_start
  lda #27
  jsr touch_y
  sta tl_ly
  cmp #$ff
  bne tt_taps
  lda #28              ; 題では 左右 どちらでも
  jsr touch_y
  sta tl_ly
tt_taps:
  lda #29
  jsr touch_tap
  sta tt_tap
  lda #30
  jsr touch_tap
  ora tt_tap
  sta tt_tap
  lda tl_ly
  cmp #$ff
  beq tt_up
  ldx tt_down
  bne tt_track
  sta tt_y0            ; 指が おりた
  lda #1
  sta tt_down
  lda #0
  sta tt_moved
  rts
tt_track:
  cpx #2               ; 試合から さわった ままの 指
  beq tt_ret
  cmp tt_y0
  bcc tt_upw
  sec                  ; 下へ
  sbc tt_y0
  cmp #24
  bcc tt_ret
  lda tt_y0
  clc
  adc #24
  sta tt_y0
  lda #$20             ; 下
  bne tt_step
tt_upw:
  lda tt_y0
  sec
  sbc tl_ly
  cmp #24
  bcc tt_ret
  lda tt_y0
  sec
  sbc #24
  sta tt_y0
  lda #$10             ; 上
tt_step:
  sta tt_bits
  lda #1
  sta tt_moved
  rts
tt_up:
  lda tt_down          ; 指が ない
  beq tt_quick
  ldx #0
  stx tt_down
  cmp #2
  beq tt_ret
  lda tt_moved
  bne tt_ret
  beq tt_go
tt_quick:
  lda tt_tap           ; 1 コマより 短い タップ
  beq tt_ret
tt_go:
  lda #1
  sta tt_start
tt_ret:
  rts

; ---- 試合: 指の 高さへ ラケットを 上下 (ふつうの 速さ)、タップで A。CPU の ときは 右は 見ない ----
game_touch:
  lda #27
  jsr touch_y
  sta tl_ly
  lda #28
  jsr touch_y
  sta tl_ry
  lda #29
  jsr touch_tap
  sta tt_tap
  lda #30
  jsr touch_tap
  sta tt_tap2
  lda tl_ly
  ldx p1y
  jsr steer
  ora pad1
  sta pad1
  lda tt_tap
  beq g_right
  lda pad1
  ora #$01             ; A
  sta pad1
g_right:
  lda level
  cmp #2               ; 2 PLAYERS だけ
  bne g_done
  lda tl_ry
  ldx p2y
  jsr steer
  ora pad2
  sta pad2
  lda tt_tap2
  beq g_done
  lda pad2
  ora #$01
  sta pad2
g_done:
  rts

steer:                 ; a = 指の y ($FF なし)、x = ラケットの 上 → a = $10 上 / $20 下 / 0
  cmp #$ff
  beq st_none
  sta tl_tmp
  txa
  clc
  adc #16              ; ラケット (32) の まん中
  sta tl_c
  lda tl_tmp
  cmp tl_c
  bcc st_up
  sec
  sbc tl_c
  cmp #2
  bcc st_none
  lda #$20
  rts
st_up:
  lda tl_c
  sec
  sbc tl_tmp
  cmp #2
  bcc st_none
  lda #$10
  rts
st_none:
  lda #0
  rts
'''
SYM.update(p1y=0x0d, tl_lock=0x0740, tl_ok=0x0741, tt_down=0x0742, tt_y0=0x0743, tt_moved=0x0744, tl_ly=0x0745, tl_ry=0x0746,
           tt_tap=0x0747, tt_tap2=0x0748, tt_bits=0x0749, tt_start=0x074a, tl_tmp=0x074b, tl_c=0x074c)   # タッチ
SRC = SRC.replace('.byte PERR', '.byte ' + ', '.join(str(e & 255) for e in PRED_ERR))
SRC += SND_SRC
SRC += TOUCH
SYM.update(PRED0=PRED[0], PRED1=PRED[1], PRED2=PRED[2])
SYM.update(HADR=HADR, TADR=TADR, TW=TW, TW2=TW * 2, TW3=TW * 3)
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
print('音: コード・表 %d バイト ($%04X〜)、BGM %d 小節 (8 分音符 = %d フレーム、1 回り %.1f 秒)' % (LAB['snd_end'] - LAB['snd_game'], LAB['snd_game'], len(MEL) // 8, TEMPO, len(MEL) * TEMPO / 60.1))
for n, s, l, r, e in LEVELS:
    if PRED[LEVELS.index((n, s, l, r, e))]:
        print('  %-6s 速さ %.3f ドット/フレーム  おくれ %2d フレーム  先よみ  ずれ %+d〜%+d (32 の うち %d つは 外れる)' % (n, s / 8, l, min(PRED_ERR), max(PRED_ERR), sum(abs(x) > 20 for x in PRED_ERR)))
    else:
        print('  %-6s 速さ %.3f ドット/フレーム  おくれ %2d フレーム  はんのう x>=%3d  ずれ %+d〜%+d' % (n, s / 8, l, r, -e, e - 1))
print('md5', hashlib.md5(d).hexdigest())
