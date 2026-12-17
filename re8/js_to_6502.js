// JS_to_6502: JavaScript (小さな 部分) を 6502 の 機械語に する コンパイラと、自前の 小さな OS (カーネル)。できあがりは iNES 形式の ROM。
//   JS_to_6502.build(ソース, { acorn, asm, font, opening, plugins: [...] }) → { rom: Uint8Array (iNES), asm: 文字列, vars: 数, code: バイト数, music: バイト数 }
// 数は 16 ビットの 整数だけ (-32768〜32767)。割り算は 切り捨て。配列は 127 個まで。関数は 自分自身を 呼べない。
// プラグイン: 命令 (calls) と カーネルの 足し (kernel)、はじめの 処理 (main) などを あとから 足せる。くわしくは README
//   { name, calls: { 'なまえ': (c, n, a, f) => { ... } }, setup(c), main(c), kernel(c, 行), ntop(c), bgm: { max(c), msg(c), start(c), part(c, i) } }
//   c は 道具の 入った もの (c.E 1 行 出す・c.ev 式・c.lit 数・c.err エラー・c.L ラベルを 作る・c.label ラベルを 置く・c.text 文字列を ROM に・c.my プラグイン ごとの 入れもの など)
(function (root) {
  'use strict';
  // よみこんだ プラグイン (使わなくても ここに あれば「この 命令は プラグイン ○○ が いります」と 教えられる)
  const known = [];
  const register = p => { if (p && p.name && !known.includes(p)) known.push(p); return p; };
  const KERNEL = `
R0 = $10
R1 = $12
R2 = $14
T0 = $16
T1 = $17
T2 = $18
T3 = $19
FRAME = $20
VFLAG = $21
PADS = $22
PADS2 = $2A
QLEN = $23
SCRX = $24
SEED = $26
QBUSY = $28
SCRY = $2C
HUDR = $2D
NT0 = $2E
NT1 = $2F
A0 = $30
A1 = $32
A2 = $34
A3 = $36
A4 = $38
PTR = $3A
MPTR = $80
MCNT = $92
MACT = $9B
MVOL = $A4
MWAV = $AD
MNOTE = $B6
MCHIP = $BF
FLASTW = $C0
FT0 = $C1
FT1 = $C2
MT0 = $50
MT1 = $51
MT2 = $52
OAM = $0200
QUE = $0300
.org $8000
RESET:
  SEI
  CLD
  LDX #$FF
  TXS
  INX
  STX $2000
  STX $2001
  STX $4010
  LDA #$40
  STA $4017
W1: BIT $2002
  BPL W1
  LDA #0
  TAX
CLR: STA $00,X
  STA $0100,X
  STA $0300,X
  STA $0400,X
  STA $0500,X
  STA $0600,X
  STA $0700,X
  INX
  BNE CLR
  LDA #$FF
HID: STA $0200,X
  INX
  BNE HID
W2: BIT $2002
  BPL W2
  LDA #$3F
  STA $2006
  LDA #$00
  STA $2006
  LDX #0
PL: LDA PALDATA,X
  STA $2007
  INX
  CPX #32
  BNE PL
  LDA #0
  STA $2006
  STA $2006
  LDA #$20
  STA $2006
  LDA #0
  STA $2006
  LDX #8
  LDY #0
NT: STA $2007
  INY
  BNE NT
  DEX
  BNE NT
  LDA #$AC
  STA SEED
  LDA #$E1
  STA SEED+1
  LDA #$0F
  STA $4015
  LDA #$88
  STA $2000
  LDA #$1E
  STA $2001
  JSR MAIN
HALT: JSR VSYNC
  JMP HALT
VSYNC:
  LDA #0
  STA VFLAG
VS1: LDA VFLAG
  BEQ VS1
  RTS
NMI:
  PHA
  TXA
  PHA
  TYA
  PHA
  LDA #0
  STA $2003
  LDA #2
  STA $4014
  LDA QBUSY
  BNE NQ2
  LDX #0
  LDY QLEN
  BEQ NQ2
NQ1: LDA QUE,X
  STA $2006
  LDA QUE+1,X
  STA $2006
  LDA QUE+2,X
  STA $2007
  INX
  INX
  INX
  DEY
  BNE NQ1
  STY QLEN
NQ2: LDA $2002
  LDA HUDR
  BEQ NS0
  LDA #0
  STA $2005
  STA $2005
  LDA #$89
  STA $2000
  JMP NS1
NS0: LDA SCRX
  STA $2005
  LDA SCRY
  STA $2005
  LDA SCRX+1
  AND #1
  ORA #$88
  STA $2000
NS1:
  LDA #1
  STA $4016
  LDA #0
  STA $4016
  LDX #8
PD: LDA $4016
  LSR A
  ROL PADS
  DEX
  BNE PD
  LDX #8
PD2: LDA $4017
  LSR A
  ROL PADS2
  DEX
  BNE PD2
  JSR MUSIC
  LDA HUDR
  BEQ NS9
  JSR SPLIT
NS9: INC FRAME
  LDA #1
  STA VFLAG
  PLA
  TAY
  PLA
  TAX
  PLA
  RTI
IRQ: RTI
TILEPUT:
  LDA QLEN
  CMP #40
  BCC TP1
  JSR VSYNC
TP1: LDA #1
  STA QBUSY
  LDA QLEN
  ASL A
  CLC
  ADC QLEN
  TAX
  LDA A1
  LSR A
  LSR A
  LSR A
  STA T0
  LDA A0
  AND #32
  BEQ TP2
  LDA #4
TP2: CLC
  ADC T0
  ADC #$20
  STA QUE,X
  LDA A1
  ASL A
  ASL A
  ASL A
  ASL A
  ASL A
  STA T0
  LDA A0
  AND #31
  ORA T0
  STA QUE+1,X
  LDA A2
  STA QUE+2,X
  INC QLEN
  LDA #0
  STA QBUSY
  RTS
; 色を かえる: VRAM の キューに $3F00 + A0 へ A2 を 書く
COLPUT:
  LDA QLEN
  CMP #40
  BCC CP1
  JSR VSYNC
CP1: LDA #1
  STA QBUSY
  LDA QLEN
  ASL A
  CLC
  ADC QLEN
  TAX
  LDA #$3F
  STA QUE,X
  LDA A0
  AND #31
  STA QUE+1,X
  LDA A2
  STA QUE+2,X
  INC QLEN
  LDA #0
  STA QBUSY
  RTS
SPRPUT:
  LDA A0
  ASL A
  ASL A
  TAX
  LDA A2+1
  BNE SPH
  LDA A3+1
  BNE SPH
  LDA A3
  CMP #232
  BCS SPH
  STA OAM,X
  LDA A1
  STA OAM+1,X
  LDA A4
  STA OAM+2,X
  LDA A2
  STA OAM+3,X
  RTS
SPRHIDE:
  LDA A0
  ASL A
  ASL A
  TAX
SPH: LDA #$FF
  STA OAM,X
  RTS
SPR16:
  LDA A0
  ASL A
  ASL A
  TAX
  LDA A2+1
  BNE S16H
  LDA A3+1
  BNE S16H
  LDA A3
  CMP #224
  BCS S16H
  STA OAM,X
  STA OAM+4,X
  ADC #8
  STA OAM+8,X
  STA OAM+12,X
  LDA A4
  STA OAM+2,X
  STA OAM+6,X
  STA OAM+10,X
  STA OAM+14,X
  LDA A2
  STA OAM+3,X
  STA OAM+11,X
  CLC
  ADC #8
  STA OAM+7,X
  STA OAM+15,X
  LDA A4
  AND #$40
  BNE S16F
  LDA A1
  STA OAM+1,X
  CLC
  ADC #1
  STA OAM+5,X
  ADC #1
  STA OAM+9,X
  ADC #1
  STA OAM+13,X
  RTS
S16F: LDA A1
  STA OAM+5,X
  CLC
  ADC #1
  STA OAM+1,X
  ADC #1
  STA OAM+13,X
  ADC #1
  STA OAM+9,X
  RTS
S16H: LDA #$FF
  STA OAM,X
  STA OAM+4,X
  STA OAM+8,X
  STA OAM+12,X
  RTS
; hud(行): 上の 行は となりの 画面 (NT1) を 止めて 見せる。スプライト 0 が あたった ところから 下を scroll(x, y) に する
SPLIT: LDX #8
  LDY #0
SW1: BIT $2002
  BVC SW2
  DEY
  BNE SW1
  DEX
  BNE SW1
  RTS
SW2: LDX #3
  LDY #0
SW3: BIT $2002
  BVS SW4
  DEY
  BNE SW3
  DEX
  BNE SW3
  RTS
SW4: LDA HUDR
  ASL A
  ASL A
  ASL A
  CLC
  ADC SCRY
  BCS SY1
  CMP #240
  BCC SY2
SY1: SEC
  SBC #240
SY2: STA NT0
  LDA SCRX+1
  AND #1
  ASL A
  ASL A
  STA NT1
  LDA NT0
  ROL A
  ROL A
  ROL A
  AND #3
  ORA NT1
  STA $2006
  LDA NT0
  STA $2005
  LDA SCRX
  STA $2005
  LDA NT0
  AND #$38
  ASL A
  ASL A
  STA NT1
  LDA SCRX
  LSR A
  LSR A
  LSR A
  ORA NT1
  STA $2006
  RTS
HUDSET: LDA HUDR
  BEQ HS9
  ASL A
  ASL A
  ASL A
  SEC
  SBC #2
  STA OAM
  LDA #$FF
  STA OAM+1
  LDA #$20
  STA OAM+2
  LDA #248
  STA OAM+3
  LDA #63
  STA A0
  LDA HUDR
  SEC
  SBC #1
  STA A1
  LDA #$FF
  STA A2
  JMP TILEPUT
HS9: RTS
; print の 行が hud の 行なら となりの 画面 (x + 32) に かく
HUDX: LDA A1
  CMP HUDR
  BCS HX9
  LDA A0
  ORA #32
  STA A0
HX9: RTS
PUTSTR:
  JSR HUDX
  LDY #0
PS1: LDA (PTR),Y
  BEQ PS9
  STA A2
  JSR TILEPUT
  INC A0
  INC PTR
  BNE PS1
  INC PTR+1
  JMP PS1
PS9: RTS
NEG0: SEC
  LDA #0
  SBC R0
  STA R0
  LDA #0
  SBC R0+1
  STA R0+1
  RTS
NEG1: SEC
  LDA #0
  SBC R1
  STA R1
  LDA #0
  SBC R1+1
  STA R1+1
  RTS
NEG2: SEC
  LDA #0
  SBC R2
  STA R2
  LDA #0
  SBC R2+1
  STA R2+1
  RTS
PUTNUM:
  JSR HUDX
  LDA R0+1
  BPL PN0
  JSR NEG0
  LDA #$FB
  STA A2
  JSR TILEPUT
  INC A0
PN0: LDA #0
  STA T1
  LDY #0
PN1: LDA #0
  STA T2
PN2: SEC
  LDA R0
  SBC POWL,Y
  STA T3
  LDA R0+1
  SBC POWH,Y
  BCC PN3
  STA R0+1
  LDA T3
  STA R0
  INC T2
  JMP PN2
PN3: LDA T2
  BNE PN4
  LDA T1
  BEQ PN5
PN4: LDA #1
  STA T1
  LDA T2
  ORA #$F0
  STA A2
  JSR TILEPUT
  INC A0
PN5: INY
  CPY #4
  BNE PN1
  LDA R0
  ORA #$F0
  STA A2
  JSR TILEPUT
  INC A0
  LDA #$FA
  STA A2
  JMP TILEPUT
POWL: .byte $10,$E8,$64,$0A
POWH: .byte $27,$03,$00,$00
MUL:
  LDA #0
  STA R2
  STA R2+1
  LDX #16
MU1: LSR R0+1
  ROR R0
  BCC MU2
  CLC
  LDA R2
  ADC R1
  STA R2
  LDA R2+1
  ADC R1+1
  STA R2+1
MU2: ASL R1
  ROL R1+1
  DEX
  BNE MU1
  LDA R2
  STA R0
  LDA R2+1
  STA R0+1
  RTS
DIV:
  LDA R1+1
  EOR R0+1
  STA T0
  LDA R1+1
  STA T1
  BPL DV1
  JSR NEG1
DV1: LDA R0+1
  BPL DV2
  JSR NEG0
DV2: LDA #0
  STA R2
  STA R2+1
  LDA R0
  ORA R0+1
  BNE DV2B
  RTS
DV2B: LDX #16
DV3: ASL R1
  ROL R1+1
  ROL R2
  ROL R2+1
  SEC
  LDA R2
  SBC R0
  TAY
  LDA R2+1
  SBC R0+1
  BCC DV4
  STA R2+1
  STY R2
  INC R1
DV4: DEX
  BNE DV3
  LDA R1
  STA R0
  LDA R1+1
  STA R0+1
  LDA T0
  BPL DV5
  JSR NEG0
DV5: LDA T1
  BPL DV6
  JSR NEG2
DV6: RTS
MOD: JSR DIV
  LDA R2
  STA R0
  LDA R2+1
  STA R0+1
  RTS
LT: SEC
  LDA R1
  SBC R0
  LDA R1+1
  SBC R0+1
  BVC LT1
  EOR #$80
LT1: BMI TRUE
FALSE: LDA #0
  STA R0
  STA R0+1
  RTS
TRUE: LDA #1
  STA R0
  LDA #0
  STA R0+1
  RTS
GE: SEC
  LDA R1
  SBC R0
  LDA R1+1
  SBC R0+1
  BVC GE1
  EOR #$80
GE1: BMI FALSE
  JMP TRUE
GT: SEC
  LDA R0
  SBC R1
  LDA R0+1
  SBC R1+1
  BVC GT1
  EOR #$80
GT1: BMI TRUE
  JMP FALSE
LE: SEC
  LDA R0
  SBC R1
  LDA R0+1
  SBC R1+1
  BVC LE1
  EOR #$80
LE1: BMI FALSE
  JMP TRUE
EQ: LDA R0
  CMP R1
  BNE FALSE
  LDA R0+1
  CMP R1+1
  BNE FALSE
  JMP TRUE
NE: LDA R0
  CMP R1
  BNE TRUE
  LDA R0+1
  CMP R1+1
  BNE TRUE
  JMP FALSE
NOT: LDA R0
  ORA R0+1
  BEQ TRUE
  JMP FALSE
SHL: LDX R0
  BEQ SH9
SH1: ASL R1
  ROL R1+1
  DEX
  BNE SH1
SH9: LDA R1
  STA R0
  LDA R1+1
  STA R0+1
  RTS
SHR: LDX R0
  BEQ SH9
SR1: LDA R1+1
  ASL A
  ROR R1+1
  ROR R1
  DEX
  BNE SR1
  JMP SH9
RAND: LDA SEED+1
  LSR A
  LDA SEED
  ROR A
  EOR SEED+1
  STA SEED+1
  ROR A
  EOR SEED
  STA SEED
  EOR SEED+1
  STA SEED+1
  RTS
RND: JSR RAND
  LDA SEED
  STA R1
  LDA SEED+1
  AND #$7F
  STA R1+1
  JMP MOD
STICK2: LDA PADS2
  JMP STK1
STICK: LDA PADS
STK1: AND #$0F
  TAX
  LDA STKTAB,X
  STA R0
  LDA #0
  STA R0+1
  RTS
STKTAB: .byte 0,3,7,0,5,4,6,5,1,2,8,1,0,3,7,0
STRIG2: LDA PADS2
  JMP STR1
STRIG: LDA PADS
STR1: BMI ST1
  JMP FALSE
ST1: LDA #$FF
  STA R0
  STA R0+1
  RTS
BEEP: LDA #$98
  STA $4004
  LDA #$08
  STA $4005
  LDA R0
  STA $4006
  LDA R0+1
  AND #7
  ORA #$38
  STA $4007
  RTS
MUSIC:
  LDY #NTOP
MS0: LDA MACT,Y
  BEQ MSN
  LDA MCNT,Y
  SEC
  SBC #1
  STA MCNT,Y
  BNE MSN
  TYA
  ASL A
  TAX
MS1: LDA (MPTR,X)
  STA MT0
  INC MPTR,X
  BNE MS2
  INC MPTR+1,X
MS2: LDA MT0
  CMP #$FA
  BCC MSNOTE
  BEQ MSWAV
  CMP #$FB
  BEQ MSVOL
  CMP #$FD
  BEQ MSJMP
  CMP #$FE
  BEQ MSEND
  CMP #$FF
  BNE MSDUR
  JSR MSOFF
MSDUR: LDA (MPTR,X)
  STA MCNT,Y
  INC MPTR,X
  BNE MSN
  INC MPTR+1,X
MSN: DEY
  BPL MS0
  RTS
MSVOL: LDA (MPTR,X)
  STA MVOL,Y
  INC MPTR,X
  BNE MS1
  INC MPTR+1,X
  JMP MS1
MSWAV: LDA (MPTR,X)
  STA MWAV,Y
  INC MPTR,X
  BNE MS1
  INC MPTR+1,X
  JMP MS1
MSJMP: LDA (MPTR,X)
  STA MT0
  INC MPTR,X
  BNE MJ1
  INC MPTR+1,X
MJ1: LDA (MPTR,X)
  STA MPTR+1,X
  LDA MT0
  STA MPTR,X
  JMP MS1
MSEND: LDA #0
  STA MACT,Y
  JSR MSOFF
  JMP MSN
MSNOTE: STX MT1
  LDX MT0
  CPY #3
  BCC MSAPU
  JMP MSX
MSAPU: CPY #1
  BEQ MSTRI
  CPY #2
  BEQ MSP2
  LDA MVOL
  ORA #$B0
  STA $4000
  LDA #$08
  STA $4001
  LDA PERL,X
  STA $4002
  LDA PERH,X
  STA $4003
  JMP MSND
MSP2: LDA MVOL+2
  ORA #$70
  STA $4004
  LDA #$08
  STA $4005
  LDA PERL,X
  STA $4006
  LDA PERH,X
  STA $4007
  JMP MSND
MSTRI: LDA #$FF
  STA $4008
  LDA TRL,X
  STA $400A
  LDA TRH,X
  STA $400B
MSND: LDX MT1
  JMP MSDUR
MSOFF: CPY #3
  BCC MO0
  JMP XOFF
MO0: CPY #1
  BEQ MO1
  CPY #2
  BEQ MO2
  LDA #$B0
  STA $4000
  RTS
MO1: LDA #$80
  STA $4008
  RTS
MO2: LDA #$70
  STA $4004
  RTS
MSTOP: LDY #NTOP
  LDA #0
MSTL: STA MACT,Y
  DEY
  BPL MSTL
  LDY #2
MSTL2: JSR MSOFF
  DEY
  BPL MSTL2
  JMP XSTOP
`;
  // オープニング: 絵を 出す 間は NMI を 止めて 書く。CHR を 2 ばんめに して、ボタンで もとに もどす
  const OPENING_ASM = `OPENING:
  LDA #0
  STA $2000
  STA $2001
  LDA #1
  STA CNTB+1
  BIT $2002
  LDA #$3F
  STA $2006
  LDA #0
  STA $2006
  LDX #0
OP1: LDA OPPAL,X
  STA $2007
  INX
  CPX #32
  BNE OP1
  LDA #$20
  STA $2006
  LDA #0
  STA $2006
  LDA T0
  BEQ OPN
  LDA #OPB
  LDX #3
  LDY #0
OPZ1: STA $2007
  INY
  BNE OPZ1
  DEX
  BNE OPZ1
  LDY #192
OPZ2: STA $2007
  DEY
  BNE OPZ2
  LDY #0
OPZ3: LDA OPAT,Y
  STA $2007
  INY
  CPY #64
  BNE OPZ3
  JMP OP2E
OPN: LDA #0
  STA R0+1
OP2: LDA R0+1
  JSR OPROW
  INC R0+1
  LDA R0+1
  CMP #30
  BNE OP2
  LDY #0
OP2A: LDA OPAT,Y
  STA $2007
  INY
  CPY #64
  BNE OP2A
OP2E:
  LDX #0
  LDA #$FF
OP3: STA OAM,X
  INX
  BNE OP3
  LDA #0
  STA SCRX
  STA SCRX+1
  STA SCRY
  STA HUDR
  BIT $2002
  STA $2005
  STA $2005
  LDA #$88
  STA $2000
  JSR VSYNC
  LDA #$1E
  STA $2001
  LDA T0
  BNE OPS0
  JMP OP4
OPS0: LDA #0
  STA R0
  LDA #30
  STA R0+1
OPS1: JSR VSYNC
  LDA PADS
  AND R1
  BEQ OPS7
  LDA #8
  STA T0
OPS7: LDA R0
  CLC
  ADC T0
  CMP #240
  BCC OPS2
  LDA #240
OPS2: STA R0
  LDA #240
  SEC
  SBC R0
  CLC
  ADC #7
  LSR A
  LSR A
  LSR A
  CMP R0+1
  BCS OPS3
  DEC R0+1
  BIT $2002
  LDA R0+1
  LSR A
  LSR A
  LSR A
  CLC
  ADC #$20
  STA $2006
  LDA R0+1
  ASL A
  ASL A
  ASL A
  ASL A
  ASL A
  STA $2006
  LDA R0+1
  JSR OPROW
OPS3: LDA #240
  SEC
  SBC R0
  CMP #240
  BNE OPS5
  LDA #0
OPS5: STA SCRY
  BIT $2002
  LDA #0
  STA $2005
  LDA SCRY
  STA $2005
  LDA #$88
  STA $2000
  LDA R0
  CMP #240
  BEQ OP4
  JMP OPS1
OP4: JSR VSYNC
  LDA PADS
  BNE OP4
OP5: JSR VSYNC
  LDA R2
  ORA R2+1
  BEQ OP5N
  LDA R2
  BNE OP5D
  DEC R2+1
OP5D: DEC R2
  LDA R2
  ORA R2+1
  BEQ OP7S
OP5N: LDA PADS
  AND R1
  BEQ OP5
OP6: JSR VSYNC
  LDA PADS
  BNE OP6
OP7S: LDA #0
  STA $2000
  STA $2001
  STA CNTB
  BIT $2002
  LDA #$3F
  STA $2006
  LDA #0
  STA $2006
  LDX #0
OP7: LDA PALDATA,X
  STA $2007
  INX
  CPX #32
  BNE OP7
  LDA #$20
  STA $2006
  LDA #0
  STA $2006
  LDX #8
  LDY #0
OP8: STA $2007
  INY
  BNE OP8
  DEX
  BNE OP8
  BIT $2002
  STA $2005
  STA $2005
  LDA #$88
  STA $2000
  JSR VSYNC
  LDA #$1E
  STA $2001
  RTS
OPROW: ASL A
  TAX
  LDA OPRO,X
  STA PTR
  LDA OPRO+1,X
  STA PTR+1
  LDY #0
ORL: LDA (PTR),Y
  BEQ ORX
  TAX
  INY
  LDA (PTR),Y
  INY
ORL2: STA $2007
  DEX
  BNE ORL2
  JMP ORL
ORX: RTS`;
  // menu(よこ, たて, "A,B,C"): カーソル (十字キーと A、タッチ) で えらぶ メニュー → 0 から 数えた 番号。
  // ゲーム機の 中で 動く ふつうの 関数を 作って 足す (ページの 側は 何も しない)
  // タッチ (touch.count など) は プラグインの 命令。ない ときは タッチの 行を 入れない (十字キーと A だけ)
  function menus(src, env, touch) {
    let ast; try { ast = env.acorn.parse(src, { ecmaVersion: 2022 }); } catch (e) { return src; }
    const found = [];
    (function walk(n) { if (!n || typeof n.type !== 'string') return; if (n.type === 'CallExpression' && n.callee.type === 'Identifier' && n.callee.name === 'menu' && n.arguments.length === 3 && n.arguments[2].type === 'Literal' && typeof n.arguments[2].value === 'string') found.push(n);
      for (const k in n) { const v = n[k]; if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v.type === 'string') walk(v); } })(ast);
    if (!found.length) return src;
    found.sort((a, b) => b.start - a.start);
    const defs = [], made = {}; let out = src;
    found.forEach((n, k) => {
      const items = n.arguments[2].value.split(/[,、]/).map(x => x.trim()).filter(Boolean), N = items.length, key = items.join(',');
      const x = src.slice(n.arguments[0].start, n.arguments[0].end), y = src.slice(n.arguments[1].start, n.arguments[1].end);
      // 同じ 中身の メニューは 1 つの 関数に まとめる
      const f = made[key] || '__menu' + k;
      out = out.slice(0, n.start) + f + '(' + x + ', ' + y + ')' + out.slice(n.end);
      if (made[key]) return; made[key] = f;
      defs.push('function ' + f + '(mx, my) {\n' + items.map((t, i) => '  print(mx + 2, my + ' + 2 * i + ', ' + JSON.stringify(t) + ');\n').join('') + '  return __menu(mx, my, ' + N + ');\n}\n');
    });
    // カーソルの 動きは 1 つの 関数を みんなで 使う (n は 項目の 数)
    defs.push('function __menu(mx, my, n) {\n  let sel = 0, p = 0, last = 0, k = 0, tx = 0;\n' +
        '  print(mx, my, "→");\n  while (pad() !== 0) vsync();\n' + (touch ? '  k = touch.count();\n' : '') + '  while (true) {\n    p = pad();\n    if (p !== last) {\n' +
        '      if ((p & 8) || (p & 4)) { print(mx, my + sel * 2, " "); if (p & 8) sel--; else sel++; if (sel < 0) sel = n - 1; if (sel > n - 1) sel = 0; print(mx, my + sel * 2, "→"); beep(400); }\n' +
        '      if (p & 128) { beep(200); return sel; }\n    }\n    last = p;\n' +
        (touch ? '    if (touch.count() > 0) { k = touch.y() / 8 - my; tx = touch.x() / 8; if (k >= 0 && k < n * 2 && tx >= mx) { k = k / 2; print(mx, my + sel * 2, " "); sel = k; print(mx, my + sel * 2, "→"); beep(200); return sel; } }\n' : '') + '    vsync();\n  }\n}\n');
    return out + '\n' + defs.join('');
  }
  // のぞき穴 最適化: R0 を 通すだけの 読み書きを へらす (同じ 行の 中だけ。ラベルを またがない)
  function peep(out) {
    const op = l => (l || '').trim().split(/\s+/)[0], arg = l => (l || '').trim().slice(4).trim(), isBr = l => /^B(NE|EQ|MI|PL|CC|CS|VC|VS)$/.test(op(l));
    const mem = x => /^(R\d|V[0-9a-f]+|T\d)(\+\d+)?(,X)?$/.test(x);
    let a = out, changed = true;
    while (changed) { changed = false; const b = [];
      for (let i = 0; i < a.length; i++) {
        const w = k => a[i + k] || '', O = k => op(w(k)), A = k => arg(w(k));
        // LDA s1 / STA R0 / LDA s2 / STA R0+1 / LDA R0 / STA d1 / LDA R0+1 / STA d2 → LDA s1 / STA R0 / STA d1 / LDA s2 / STA R0+1 / STA d2
        if (O(0) === 'LDA' && O(1) === 'STA' && A(1) === 'R0' && O(2) === 'LDA' && O(3) === 'STA' && A(3) === 'R0+1' && O(4) === 'LDA' && A(4) === 'R0' && O(5) === 'STA' && O(6) === 'LDA' && A(6) === 'R0+1' && O(7) === 'STA'
          && mem(A(5)) && mem(A(7)) && !/^R0/.test(A(5)) && !/^R0/.test(A(7)) && A(2) !== A(5) && A(0) !== A(5)) {
          b.push(w(0), w(1), '  STA ' + A(5), w(2), w(3), '  STA ' + A(7)); i += 7; changed = true; continue; }
        // LDA R0 / STA d1 / LDA R0+1 / STA d2 / LDA d1 / STA R0 / LDA d2 / STA R0+1 → 前の 4 行だけ
        if (O(0) === 'LDA' && A(0) === 'R0' && O(1) === 'STA' && O(2) === 'LDA' && A(2) === 'R0+1' && O(3) === 'STA' && O(4) === 'LDA' && A(4) === A(1) && O(5) === 'STA' && A(5) === 'R0'
          && O(6) === 'LDA' && A(6) === A(3) && O(7) === 'STA' && A(7) === 'R0+1' && mem(A(1)) && mem(A(3)) && !isBr(w(8))) {
          b.push(w(0), w(1), w(2), w(3)); i += 7; changed = true; continue; }
        // STA x / LDA x → STA x (A は もう x)
        if (O(0) === 'STA' && O(1) === 'LDA' && A(0) === A(1) && mem(A(0)) && !isBr(w(2))) { b.push(w(0)); i += 1; changed = true; continue; }
        b.push(w(0)); }
      a = b; }
    out.length = 0; out.push(...a);
  }
  function build(src, env) {
    const acorn = env.acorn, asm = env.asm, font = env.font, plugins = env.plugins || [];
    // プラグインの 命令の 表 (あとから 足した ものが 勝つ)
    const pcall = {}; plugins.forEach(p => { for (const k in p.calls || {}) pcall[k] = p; });
    src = menus(src, env, !!pcall['touch.count']);
    const ast = acorn.parse(src, { ecmaVersion: 2022, locations: true });
    // オープニングの 絵で ぜんぶ 色 0 の タイル (上から 流す ときの 空白)。なければ -1
    let opB = null; const opBlank = () => { if (opB !== null) return opB; opB = -1; const o = env.opening; if (!o || !o.chr) return opB;
      const c = typeof o.chr === 'string' ? (typeof atob === 'function' ? Uint8Array.from(atob(o.chr), q => q.charCodeAt(0)) : new Uint8Array(Buffer.from(o.chr, 'base64'))) : o.chr;
      for (let t = 0; t * 16 < c.length && t < 256; t++) { let z = true; for (let k = 0; k < 16; k++) if (c[t * 16 + k]) { z = false; break; } if (z) { opB = t; break; } }
      return opB; };
    const out = [], strs = [], pcs = [], utexts = [], vars = {}, arrs = {}, funcs = {}, romt = {}; let next = 0x0400, lab = 0, fn = '', hudUsed = false, opUsed = false;
    const chr = new Uint8Array(8192), pal = [0x21, 0x29, 0x17, 0x30, 0x21, 0x1A, 0x27, 0x30, 0x21, 0x12, 0x22, 0x30, 0x21, 0x0F, 0x10, 0x30,
      0x21, 0x16, 0x27, 0x30, 0x21, 0x2A, 0x28, 0x30, 0x21, 0x12, 0x22, 0x30, 0x21, 0x0F, 0x10, 0x30];
    // 文字: RE-BASIC と 同じ 8×8 の 字。使った 字だけ タイルに する (上から 下へ)。数字は $F0〜、空白 $FA、- $FB
    const glyph = {}; let nextCh = 0xEF, maxUser = 0;
    const drawCh = (id, ch) => { (font[ch] || []).forEach((b, y) => { chr[id * 16 + y] = b; chr[id * 16 + 8 + y] = b; }); glyph[ch] = id; };
    for (let d = 0; d < 10; d++) drawCh(0xF0 + d, String(d)); glyph[' '] = 0xFA; glyph['　'] = 0xFA; drawCh(0xFB, '-');
    const tileOf = (n, ch) => { if (ch in glyph) return glyph[ch]; if (!font[ch]) err(n, '「' + ch + '」は 使えない 字です (英数字・かな・記号だけ)'); if (nextCh < 16) err(n, '字の 種類が 多すぎます'); drawCh(nextCh, ch); return nextCh--; };
    const tracks = [];
    // MML (T O L V < > # + - . R & [ ]n、]0 は ずっと。& は タイ (前の 音を のばす)。@ と Q は 読みとばす) → [音, 長さ(コマ)] の 列。音チップの ドライバ (MUSIC) が 1/60 秒ごとに 読む
    function mml(n, text, id, wav) {
      const s = String(text).toUpperCase().replace(/\s+/g, ''); let i = 0;
      const numOf = () => { let v = ''; while (/[0-9]/.test(s[i] || '')) v += s[i++]; return v === '' ? null : +v; };
      const seq = () => { const a = []; while (i < s.length) { const c = s[i++];
          if (c === '[') { const body = seq(), k = numOf(); a.push({ loop: body, n: k === null ? 2 : k }); }
          else if (c === ']') break;
          else if ('CDEFGABR'.includes(c)) { let sh = 0; while ('#+-'.includes(s[i] || ' ')) sh += s[i++] === '-' ? -1 : 1; const l = numOf(); let dot = 0; while (s[i] === '.') { dot++; i++; } a.push({ n: c, sh, l, dot }); }
          else if ('TOLV'.includes(c)) a.push({ c, v: numOf() });
          else if (c === '@') { if (s[i] === 'F') i++; const k = numOf(); if (wav && k !== null) a.push({ w: k }); }
          else if (c === 'Q') numOf();
          else if (c === '&') a.push({ tie: 1 });
          else if (c === '<' || c === '>') a.push({ c });
          else err(n, 'MML の ' + c + ' は 使えません'); } return a; };
      const prog = seq(), out = []; let tie = 0, oct = 4, len = 4, tempo = 120, frac = 0, loopAt = -1, guard = 0;
      const run = a => { for (const e of a) { if (++guard > 20000) err(n, '曲が 長すぎます');
          if (e.loop) { if (e.n === 0) { loopAt = out.length; run(e.loop); out.push('$FD', '<M' + id + '+' + loopAt, '>M' + id + '+' + loopAt); return true; } for (let k = 0; k < e.n; k++) if (run(e.loop)) return true; continue; }
          if (e.tie) { tie = 1; continue; }
          if (e.w !== undefined) { out.push('$FA', e.w & 15); continue; }
          if (e.c === 'T') tempo = e.v || 120; else if (e.c === 'O') oct = e.v === null ? 4 : e.v; else if (e.c === 'L') len = e.v || 4; else if (e.c === 'V') out.push('$FB', Math.max(0, Math.min(15, e.v === null ? 10 : e.v))); else if (e.c === '<') oct--; else if (e.c === '>') oct++;
          else if (e.n) { let d = 14400 / tempo / (e.l || len); for (let k = 0, x = d / 2; k < e.dot; k++, x /= 2) d += x; d += frac; let f = Math.max(1, Math.round(d)); frac = d - f;
            let v = e.n === 'R' ? '$FF' : tie && out.length ? '$FC' : Math.max(0, Math.min(95, oct * 12 + { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[e.n] + e.sh)); tie = 0;
            while (f > 0) { const k = Math.min(255, f); out.push(v, k); f -= k; if (v !== '$FF') v = '$FC'; } } } return false; };
      if (!run(prog)) out.push('$FE');
      if (out.length > 3000) err(n, '曲が 長すぎます');
      return out;
    }
    const err = (n, m) => { const e = new Error((n && n.loc ? n.loc.start.line + ' 行目: ' : '') + m); e.line = n && n.loc && n.loc.start.line; throw e; };
    const E = s => out.push('  ' + s), L = () => 'L' + (++lab), label = l => out.push(l + ':');
    const alloc = (key, n) => { const a = next; next += n * 2; if (next > 0x0800) throw new Error('変数が 多すぎます (メモリは 1024 バイトまで)'); vars[key] = a; return a; };
    const find = name => (fn + '.' + name) in vars ? fn + '.' + name : ('.' + name) in vars ? '.' + name : null;
    const V = (n, name) => { const k = find(name); if (!k) err(n, name + ' が ありません (let で 作ってから 使います)'); return 'V' + vars[k].toString(16); };
    const decl = name => { const k = fn + '.' + name; if (!(k in vars)) alloc(k, 1); return 'V' + vars[k].toString(16); };
    const num = (n, v) => { if (typeof v !== 'number' || !Number.isInteger(v)) err(n, '数は 整数だけです'); if (v < -32768 || v > 65535) err(n, '数は -32768〜32767 です'); return v & 0xFFFF; };
    const lit = v => { E('LDA #' + (v & 255)); E('STA R0'); E('LDA #' + (v >> 8 & 255)); E('STA R0+1'); };
    const push = () => { E('LDA R0'); E('PHA'); E('LDA R0+1'); E('PHA'); };
    const popTo = d => { E('PLA'); E('STA ' + d + '+1'); E('PLA'); E('STA ' + d); };
    const name = c => c.type === 'Identifier' ? c.name : c.type === 'MemberExpression' && !c.computed && c.object.type === 'Identifier' ? c.object.name + '.' + c.property.name : '';
    const rowsOf = (n, a) => { if (!a || a.type !== 'ArrayExpression' || a.elements.length !== 8) err(n, '絵は 8 行の 文字列で 書きます'); return a.elements.map(e => { if (!e || e.type !== 'Literal' || typeof e.value !== 'string' || e.value.length !== 8) err(n, '絵の 1 行は 8 文字です'); return [...e.value].map(ch => { const v = parseInt(ch, 4); if (!(v >= 0)) err(n, '絵の 色は 0〜3 です'); return v; }); }); };
    const setTile = (n, table) => { const a = n.arguments; if (!a[0] || a[0].type !== 'Literal') err(n, '番号は 数で 書きます'); const id = a[0].value; if (!(id >= 0 && id < 256)) err(n, '番号は 0〜255 です'); if (table === 0 && id > maxUser) maxUser = id;
      rowsOf(n, a[1]).forEach((r, y) => { let p0 = 0, p1 = 0; r.forEach((c, x) => { if (c & 1) p0 |= 128 >> x; if (c & 2) p1 |= 128 >> x; }); chr[table + id * 16 + y] = p0; chr[table + id * 16 + 8 + y] = p1; }); };
    const args = (n, regs, min) => { const a = n.arguments; if (a.length < min || a.length > regs.length) err(n, '( ) の 中の 数が 合いません');
      if (a.every(flat)) a.forEach((x, i) => evTo(x, regs[i]));
      else { a.forEach(x => { ev(x); push(); }); for (let i = a.length - 1; i >= 0; i--) popTo(regs[i]); } for (let i = a.length; i < regs.length; i++) { E('LDA #0'); E('STA ' + regs[i]); E('STA ' + regs[i] + '+1'); } };
    // 速く する ための 道具 (2026-12-11): 副作用の ない 簡単な 式は、スタックを 使わずに 直接 読む
    const isVar = x => x && x.type === 'Identifier' && !!find(x.name);
    const isNum = x => x && x.type === 'Literal' && (typeof x.value === 'boolean' || (typeof x.value === 'number' && Number.isInteger(x.value) && x.value >= -32768 && x.value <= 65535));
    // 256 バイトまでの 表を Y で 読む: Y を 用意して「D1+k,Y」を かえす。番号が 変数±数 なら 足し算を 表の 場所に まぜる
    const romY = x => { const r = romt[x.object.name], p = x.property;
      if (isVar(p)) { E('LDY ' + V(p, p.name)); return 'D' + r.id + ',Y'; }
      if (p.type === 'BinaryExpression' && (p.operator === '+' || p.operator === '-') && isVar(p.left) && isNum(p.right) && numOf(p.right) < 256) { const k = numOf(p.right); E('LDY ' + V(p.left, p.left.name)); return 'D' + r.id + (p.operator === '+' ? '+' : '-') + k + ',Y'; }
      ev(p); E('LDY R0'); return 'D' + r.id + ',Y'; };
    const isRomt = x => x && x.type === 'MemberExpression' && x.computed && x.object.type === 'Identifier' && romt[x.object.name] && !find(x.object.name) && (isNum(x.property) || isVar(x.property) ||
      (romt[x.object.name].data.length <= 256 && x.property.type === 'BinaryExpression' && (x.property.operator === '+' || x.property.operator === '-') && isVar(x.property.left) && isNum(x.property.right) && numOf(x.property.right) < 256));
    const simple = x => isNum(x) || isVar(x) || isRomt(x) || (x && x.type === 'MemberExpression' && x.computed && x.object.type === 'Identifier' && !!find(x.object.name) && (isNum(x.property) || isVar(x.property)));
    // R0 だけを 使う 式 (R1・A0〜 を こわさない): simple か「simple + 数/変数」
    const flat = x => simple(x) || (x && x.type === 'BinaryExpression' && ['+', '-', '&', '|', '^'].includes(x.operator) && simple(x.left) && (isNum(x.right) || isVar(x.right)));
    // simple な 式を そのまま d (R0・R1・A0 など) へ
    const evTo = (x, d) => {
      if (isNum(x) || isVar(x)) { const [lo, hi] = opnd(x); E('LDA ' + lo); E('STA ' + d); E('LDA ' + hi); E('STA ' + d + '+1'); return; }
      if (isRomt(x) && !isNum(x.property) && romt[x.object.name].data.length <= 256) { E('LDA ' + romY(x)); E('STA ' + d); E('LDA #0'); E('STA ' + d + '+1'); return; }
      if (x.type === 'MemberExpression' && !isRomt(x) && isVar(x.property)) { const v = V(x, x.object.name); idxX(x.property); E('LDA ' + v + ',X'); E('STA ' + d); E('LDA ' + v + '+1,X'); E('STA ' + d + '+1'); return; }
      ev(x); if (d !== 'R0') { E('LDA R0'); E('STA ' + d); E('LDA R0+1'); E('STA ' + d + '+1'); } };
    const numOf = x => typeof x.value === 'boolean' ? (x.value ? 1 : 0) : x.value & 0xFFFF;
    // 配列の 番号を X に (番号が 変数なら R0 を 通さない)
    const idxX = p => { if (isVar(p)) { E('LDA ' + V(p, p.name)); E('ASL A'); E('TAX'); } else { ev(p); E('LDA R0'); E('ASL A'); E('TAX'); } };
    // 右が 数か 変数の とき、その 下位・上位 バイトの 書き方 (#数 か 番地)
    const opnd = x => { if (isNum(x)) { const v = numOf(x); return ['#' + (v & 255), '#' + (v >> 8 & 255)]; } const v = V(x, x.name); return [v, v + '+1']; };
    const BIN = { '*': 'MUL', '/': 'DIV', '%': 'MOD', '<': 'LT', '>': 'GT', '<=': 'LE', '>=': 'GE', '===': 'EQ', '==': 'EQ', '!==': 'NE', '!=': 'NE', '<<': 'SHL', '>>': 'SHR' };
    function ev(n) {
      switch (n.type) {
        case 'Literal': if (typeof n.value === 'boolean') return lit(n.value ? 1 : 0); return lit(num(n, n.value));
        case 'Identifier': { const v = V(n, n.name); E('LDA ' + v); E('STA R0'); E('LDA ' + v + '+1'); E('STA R0+1'); return; }
        case 'MemberExpression': {
          if (!n.computed && n.property.name === 'length' && n.object.type === 'Identifier' && arrs[find(n.object.name)]) return lit(arrs[find(n.object.name)]);
          if (n.object.type === 'Identifier' && romt[n.object.name] && !find(n.object.name)) { const r = romt[n.object.name]; if (!n.computed) { if (n.property.name === 'length') return lit(r.data.length); err(n, 'この 書き方は 使えません'); }
            // 256 バイトまでの 表は Y で 直接 読む (速い)
            if (r.data.length <= 256) { E('LDA ' + romY(n)); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
            if (isNum(n.property) && numOf(n.property) < r.data.length) { E('LDA D' + r.id + '+' + numOf(n.property)); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
            ev(n.property); E('CLC'); E('LDA R0'); E('ADC #<D' + r.id); E('STA T0'); E('LDA R0+1'); E('ADC #>D' + r.id); E('STA T1'); E('LDY #0'); E('LDA (T0),Y'); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
          if (!n.computed || n.object.type !== 'Identifier') err(n, 'この 書き方は 使えません');
          const v = V(n, n.object.name); idxX(n.property); E('LDA ' + v + ',X'); E('STA R0'); E('LDA ' + v + '+1,X'); E('STA R0+1'); return; }
        case 'UnaryExpression': ev(n.argument); if (n.operator === '-') E('JSR NEG0'); else if (n.operator === '!') E('JSR NOT'); else if (n.operator !== '+') err(n, n.operator + ' は 使えません'); return;
        case 'LogicalExpression': { const e = L(); ev(n.left); E('LDA R0'); E('ORA R0+1'); if (n.operator === '&&') { E('BNE *+5'.replace('*+5', e + 'A')); E('JMP ' + e); label(e + 'A'); } else if (n.operator === '||') { E('BEQ ' + e + 'A'); E('JMP ' + e); label(e + 'A'); } else err(n, n.operator + ' は 使えません'); ev(n.right); label(e); return; }
        case 'ConditionalExpression': { const a = L(), b = L(); ev(n.test); E('LDA R0'); E('ORA R0+1'); E('BNE ' + a + 'T'); E('JMP ' + a); label(a + 'T'); ev(n.consequent); E('JMP ' + b); label(a); ev(n.alternate); label(b); return; }
        case 'BinaryExpression': {
          const o = n.operator;
          // 右が 数か 変数で、+ - & | ^ なら、R0 に 直接 計算する
          if ((isNum(n.right) || isVar(n.right)) && (o === '+' || o === '-' || o === '&' || o === '|' || o === '^')) { const [lo, hi] = opnd(n.right);
            const op = { '+': 'ADC', '-': 'SBC', '&': 'AND', '|': 'ORA', '^': 'EOR' }[o];
            if (isVar(n.left)) { const v = V(n.left, n.left.name); if (o === '+') E('CLC'); if (o === '-') E('SEC'); E('LDA ' + v); E(op + ' ' + lo); E('STA R0'); E('LDA ' + v + '+1'); E(op + ' ' + hi); E('STA R0+1'); return; }
            ev(n.left); if (o === '+') E('CLC'); if (o === '-') E('SEC');
            E('LDA R0'); E(op + ' ' + lo); E('STA R0'); E('LDA R0+1'); E(op + ' ' + hi); E('STA R0+1'); return; }
          // 数で ずらす (<< 3 など) は その 場で (ループしない)
          if ((o === '<<' || o === '>>') && isNum(n.right) && numOf(n.right) >= 1 && numOf(n.right) <= 15) { let k = numOf(n.right); ev(n.left);
            if (k >= 8) { k -= 8; if (o === '<<') { E('LDA R0'); E('STA R0+1'); E('LDA #0'); E('STA R0'); } else { const l = L(); E('LDA R0+1'); E('STA R0'); E('AND #$80'); E('BEQ ' + l); E('LDA #$FF'); label(l); E('STA R0+1'); } }
            for (let i = 0; i < k; i++) { if (o === '<<') { E('ASL R0'); E('ROL R0+1'); } else { E('LDA R0+1'); E('ASL A'); E('ROR R0+1'); E('ROR R0'); } }
            return; }
          ev(n.left); if (simple(n.right)) { E('LDA R0'); E('STA R1'); E('LDA R0+1'); E('STA R1+1'); ev(n.right); } else { push(); ev(n.right); popTo('R1'); }
          if (o === '+') { E('CLC'); E('LDA R1'); E('ADC R0'); E('STA R0'); E('LDA R1+1'); E('ADC R0+1'); E('STA R0+1'); }
          else if (o === '-') { E('SEC'); E('LDA R1'); E('SBC R0'); E('STA R0'); E('LDA R1+1'); E('SBC R0+1'); E('STA R0+1'); }
          else if (o === '&' || o === '|' || o === '^') { const op = { '&': 'AND', '|': 'ORA', '^': 'EOR' }[o]; E('LDA R1'); E(op + ' R0'); E('STA R0'); E('LDA R1+1'); E(op + ' R0+1'); E('STA R0+1'); }
          else if (BIN[o]) E('JSR ' + BIN[o]); else err(n, o + ' は 使えません');
          return; }
        case 'UpdateExpression': return assign(n, n.argument, { type: 'BinaryExpression', operator: n.operator[0], left: n.argument, right: { type: 'Literal', value: 1 }, loc: n.loc });
        case 'AssignmentExpression': return assign(n, n.left, n.operator === '=' ? n.right : { type: 'BinaryExpression', operator: n.operator.slice(0, -1), left: n.left, right: n.right, loc: n.loc });
        case 'CallExpression': return call(n);
        default: err(n, 'この 書き方は 使えません (' + n.type + ')');
      }
    }
    function assign(n, t, val) {
      if (t.type === 'Identifier') { ev(val); const v = V(t, t.name); E('LDA R0'); E('STA ' + v); E('LDA R0+1'); E('STA ' + v + '+1'); return; }
      if (t.type === 'MemberExpression' && t.computed && t.object.type === 'Identifier') { const v = V(t, t.object.name); ev(val); if (isNum(t.property)) { const o = (numOf(t.property) & 255) * 2 & 255; E('LDA R0+1'); E('STA ' + v + '+' + (o + 1)); E('LDA R0'); E('STA ' + v + '+' + o); return; }
        if (isVar(t.property)) { idxX(t.property); E('LDA R0+1'); E('STA ' + v + '+1,X'); E('LDA R0'); E('STA ' + v + ',X'); return; } push(); ev(t.property); E('LDA R0'); E('ASL A'); E('TAX'); E('PLA'); E('STA ' + v + '+1,X'); E('STA R0+1'); E('PLA'); E('STA ' + v + ',X'); E('STA R0'); return; }
      err(n, 'ここには 入れられません');
    }
    function call(n) {
      let f = name(n.callee), a = n.arguments;
      if (funcs[f]) { const ps = funcs[f].params; if (a.length !== ps.length) err(n, f + ' の ( ) の 中の 数が 合いません'); if (fn === f) err(n, '関数の 中から 自分自身は 呼べません'); if (a.every(flat)) a.forEach((x, i) => evTo(x, ps[i])); else { a.forEach(x => { ev(x); push(); }); for (let i = a.length - 1; i >= 0; i--) popTo(ps[i]); } E('JSR F_' + f); return; }
      // 2 人目 (stick(1)・strig(1)・pad(1))。( ) の 中は 0 か 1 の 数だけ
      const two = a => { if (!a.length) return false; if (a.length > 1 || a[0].type !== 'Literal' || (a[0].value !== 0 && a[0].value !== 1)) err(n, f + '(0) か ' + f + '(1) と 書きます'); return a[0].value === 1; };
      // プラグインの 命令 (8BIT-HUB の うた・タッチ・保存 など)
      if (pcall[f]) { const p = pcall[f]; return p.calls[f](pctx.get(p), n, a, f); }
      switch (f) {
        case 'vsync': return E('JSR VSYNC');
        // color(番号, 色): 色を とちゅうで かえる (0〜15 背景、16〜31 スプライト)。0 は ぜんたいの 背景色
        case 'color': if (a.length !== 2) err(n, 'color(番号, 色) と 書きます'); ev(a[0]); push(); ev(a[1]); E('LDA R0'); E('STA A2'); popTo('A0'); return E('JSR COLPUT');
        // opening(): オープニングの 絵 (env.opening) を 出して、A・B・START を おすまで まつ (絵が なければ 何も しない)
        // opening(ボタン, コマ): ボタン (A 128・B 64・START 16・SELECT 32 の 和、なしは A・B・START) で すすむ。コマ (60 で 1 秒) たつと 自動で すすむ (0 は まつ)
        case 'opening': { if (!env.opening) return; opUsed = true;   // 絵が ない ときは 何も しない
          const lit = (x, d) => x == null ? d : x.type === 'Literal' && typeof x.value === 'number' ? x.value | 0 : err(n, 'opening(ボタン, コマ) は 数で 書きます');
          const m = lit(a[0], 0xD0) & 255 || 0xD0, fr = Math.max(0, Math.min(65535, lit(a[1], 0))), sl = opBlank() < 0 ? 0 : Math.max(0, Math.min(8, lit(a[2], 0)));
          E('LDA #' + sl); E('STA T0'); E('LDA #' + m); E('STA R1'); E('LDA #' + (fr & 255)); E('STA R2'); E('LDA #' + (fr >> 8)); E('STA R2+1'); return E('JSR OPENING'); }
        case 'stick': return E(two(a) ? 'JSR STICK2' : 'JSR STICK');
        case 'strig': return E(two(a) ? 'JSR STRIG2' : 'JSR STRIG');
        case 'pad': E(two(a) ? 'LDA PADS2' : 'LDA PADS'); E('STA R0'); E('LDA #0'); E('STA R0+1'); return;
        case 'frame': E('LDA FRAME'); E('STA R0'); E('LDA #0'); E('STA R0+1'); return;
        case 'rnd': if (a.length !== 1) err(n, 'rnd(n) と 書きます');
          // 2 の べき (2・4・…・256) なら わり算 しない (同じ 数が 出る)
          if (isNum(a[0]) && numOf(a[0]) >= 2 && numOf(a[0]) <= 256 && (numOf(a[0]) & (numOf(a[0]) - 1)) === 0) { E('JSR RAND'); E('LDA SEED'); E('AND #' + (numOf(a[0]) - 1)); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
          ev(a[0]); return E('JSR RND');
        case 'beep': if (a.length) ev(a[0]); else lit(200); return E('JSR BEEP');
        case 'scroll': if (a.length !== 1 && a.length !== 2) err(n, 'scroll(x) か scroll(x, y) と 書きます'); ev(a[0]); E('LDA R0'); E('STA SCRX'); E('LDA R0+1'); E('STA SCRX+1');
          if (a.length === 2) { ev(a[1]); E('LDA R0'); E('STA SCRY'); } return;
        // hud(行): 上の 行を 止める (スコア など)。スプライト 0 を 使う。hud(0) で やめる
        case 'hud': { if (a.length !== 1) err(n, 'hud(行の 数) と 書きます (0〜20)'); hudUsed = true; ev(a[0]); E('LDA R0'); E('STA HUDR'); E('JSR HUDSET'); return; }
        case 'bgm': { let rep = null; // さいごが true (ずっと) / 数 (その 回数、0 は ずっと) なら くりかえし
          if (a.length > 1 && a[a.length - 1].type === 'Literal' && typeof a[a.length - 1].value !== 'string') { const v = a[a.length - 1].value; a = a.slice(0, -1);
            if (v === true) rep = 0; else if (v === false) rep = null; else if (typeof v === 'number' && Number.isInteger(v) && v >= 0 && v <= 255) rep = v === 1 ? null : v; else err(n, 'bgm の さいごは true (ずっと くりかえす) か 回数です'); }
          // 4 つめから 先の パートは プラグイン (bgm.max・bgm.start・bgm.part) が 鳴らす。ない ときは 3 パートまで
          const bx = pbgm ? pbgm.p.bgm : null, bmax = bx ? bx.max(pbgm.c) : 3;
          if (a.length < 1 || a.length > bmax) err(n, bx ? bx.msg(pbgm.c) : 'bgm は 1〜3 パートです (4 つめから 先は プラグインが いります)'); E('JSR MSTOP'); if (a.length > 3) bx.start(pbgm.c);
          a.forEach((x, i) => { if (x.type !== 'Literal' || typeof x.value !== 'string') err(n, 'bgm の 中は 文字列で 書きます'); const id = tracks.length; tracks.push(null); tracks[id] = mml(n, rep === null ? x.value : '[' + x.value + ']' + rep, id, i >= 3); if (i >= 3) bx.part(pbgm.c, i);
            E('LDA #<M' + id); E('STA MPTR+' + i * 2); E('LDA #>M' + id); E('STA MPTR+' + (i * 2 + 1)); E('LDA #1'); E('STA MCNT+' + i); E('LDA #10'); E('STA MVOL+' + i); E('LDA #1'); E('STA MACT+' + i); }); return; }
        case 'bgm.stop': return E('JSR MSTOP');
        case 'sprite.put': args(n, ['A0', 'A1', 'A2', 'A3', 'A4'], 4); return E('JSR SPRPUT');
        // 16×16 を 1 回で: 番号 n〜n+3 を 使う。絵は t (左上)・t+1 (右上)・t+2 (左下)・t+3 (右下)。色の 64 (左右 反対) も そのまま
        case 'sprite.put16': args(n, ['A0', 'A1', 'A2', 'A3', 'A4'], 4); return E('JSR SPR16');
        case 'sprite.hide': args(n, ['A0'], 1); return E('JSR SPRHIDE');
        case 'tile.put': args(n, ['A0', 'A1', 'A2'], 3); return E('JSR TILEPUT');
        // putch(よこ, たて, "文字の ならび", 番号): ならびの 番号 (0 から) の 字を 1 つ 出す (名前を えらぶ 画面など)
        case 'putch': { if (a.length !== 4 || a[2].type !== 'Literal' || typeof a[2].value !== 'string') err(n, 'putch(よこ, たて, "文字の ならび", 番号) と 書きます');
          const tl = [...a[2].value].map(ch => tileOf(n, ch)), tk = tl.join(','); let id = pcs.findIndex(x => x.join(',') === tk); if (id < 0) id = pcs.push(tl) - 1;
          ev(a[0]); push(); ev(a[1]); push(); ev(a[3]); E('LDX R0'); E('LDA PC' + id + ',X'); E('STA A2'); E('LDA #0'); E('STA A2+1'); popTo('A1'); popTo('A0'); return E('JSR TILEPUT'); }
        case 'print': {
          if (a.length !== 3) err(n, 'print(よこ, たて, 文字か 数) と 書きます');
          if (a[2].type === 'Literal' && typeof a[2].value === 'string') { const tl = [...a[2].value].map(ch => tileOf(n, ch)), tk = tl.join(','); let id = strs.findIndex(x => x.join(',') === tk); if (id < 0) id = strs.push(tl) - 1; ev(a[0]); push(); ev(a[1]); E('LDA R0'); E('STA A1'); popTo('A0'); E('LDA #<S' + id); E('STA PTR'); E('LDA #>S' + id); E('STA PTR+1'); return E('JSR PUTSTR'); }
          ev(a[0]); push(); ev(a[1]); push(); ev(a[2]); popTo('A1'); popTo('A0'); return E('JSR PUTNUM'); }
        case 'Math.abs': { ev(a[0]); const l = L(); E('LDA R0+1'); E('BPL ' + l); E('JSR NEG0'); label(l); return; }
        case 'Math.floor': case 'Math.round': case 'Math.trunc': return ev(a[0]);
        case 'Math.min': case 'Math.max': { ev(a[0]); push(); ev(a[1]); popTo('R1'); const l = L(); push(); E('LDA R1'); E('PHA'); E('LDA R1+1'); E('PHA'); E('JSR ' + (f === 'Math.min' ? 'LT' : 'GT')); E('LDA R0'); E('TAX'); popTo('R1'); popTo('R0'); E('TXA'); E('BEQ ' + l); E('LDA R1'); E('STA R0'); E('LDA R1+1'); E('STA R0+1'); label(l); return; }
        case 'sprite.set': case 'tile.set': case 'palette.bg': case 'palette.sprite': return err(n, f + ' は プログラムの いちばん 外に 書きます');
        default: { const k = known.find(p => p.calls && f && Object.prototype.hasOwnProperty.call(p.calls, f));   // よみこんで ある けれど 使って いない プラグインの 命令
          if (k) err(n, f + ' は プラグイン ' + k.name + ' が いります'); err(n, (f || 'この 呼び出し') + ' は 使えません'); }
      }
    }
    const loops = [];
    const CMPS = { '===': 1, '==': 1, '!==': 1, '!=': 1, '<': 1, '>': 1, '<=': 1, '>=': 1 };
    const test = (n, no) => {
      if (n.type === 'BinaryExpression' && CMPS[n.operator]) {
        let o = n.operator, a = n.left, b = n.right;
        // 右が 数か ふつうの 変数: 左を R0 に して、右と 直接 くらべる (速い)
        if (isNum(b) && numOf(b) === 0 && (o === '<' || o === '>=')) { const y = L(); if (isVar(a)) E('LDA ' + V(a, a.name) + '+1'); else { ev(a); E('LDA R0+1'); } E((o === '<' ? 'BMI ' : 'BPL ') + y); E('JMP ' + no); label(y); return; }
        if (isNum(b) || isVar(b)) { let A0 = 'R0', A1 = 'R0+1';
          if (isVar(a) || isNum(a)) [A0, A1] = opnd(a);
          else if (isRomt(a) && !isNum(a.property) && romt[a.object.name].data.length <= 256) { A0 = romY(a); A1 = '#0'; }
          else if (a.type === 'MemberExpression' && simple(a) && !isRomt(a) && isVar(a.property)) { const v = V(a, a.object.name); idxX(a.property); A0 = v + ',X'; A1 = v + '+1,X'; }
          else ev(a);
          const [lo, hi] = opnd(b), y = L();
          if (o === '===' || o === '==') { E('LDA ' + A0); E('CMP ' + lo); E('BNE ' + y + 'N'); E('LDA ' + A1); E('CMP ' + hi); E('BEQ ' + y); label(y + 'N'); E('JMP ' + no); label(y); return; }
          if (o === '!==' || o === '!=') { E('LDA ' + A0); E('CMP ' + lo); E('BNE ' + y); E('LDA ' + A1); E('CMP ' + hi); E('BNE ' + y); E('JMP ' + no); label(y); return; }
          const [p0, p1, q0, q1] = o === '<' || o === '>=' ? [A0, A1, lo, hi] : [lo, hi, A0, A1];
          E('SEC'); E('LDA ' + p0); E('SBC ' + q0); E('LDA ' + p1); E('SBC ' + q1); E('BVC ' + y + 'V'); E('EOR #$80'); label(y + 'V');
          if (o === '<' || o === '>') { E('BMI ' + y); E('JMP ' + no); } else { E('BPL ' + y); E('JMP ' + no); }
          label(y); return; }
        // R1 = 左、R0 = 右 (もとの 順に 計算する)。両方 simple なら 直接
        if (simple(a) && simple(b)) { evTo(a, 'R1'); evTo(b, 'R0'); } else {
        ev(a); if (simple(b)) { E('LDA R0'); E('STA R1'); E('LDA R0+1'); E('STA R1+1'); ev(b); } else { push(); ev(b); popTo('R1'); } }
        const y = L();
        if (o === '===' || o === '==') { E('LDA R1'); E('CMP R0'); E('BNE ' + y + 'N'); E('LDA R1+1'); E('CMP R0+1'); E('BEQ ' + y); label(y + 'N'); E('JMP ' + no); label(y); return; }
        if (o === '!==' || o === '!=') { E('LDA R1'); E('CMP R0'); E('BNE ' + y); E('LDA R1+1'); E('CMP R0+1'); E('BNE ' + y); E('JMP ' + no); label(y); return; }
        // 符号つきで くらべる: < は R1 - R0 が 負、> は R0 - R1 が 負、<= は R0 - R1 が 負で ない、>= は R1 - R0 が 負で ない
        const [p, q] = o === '<' || o === '>=' ? ['R1', 'R0'] : ['R0', 'R1'];
        E('SEC'); E('LDA ' + p); E('SBC ' + q); E('LDA ' + p + '+1'); E('SBC ' + q + '+1'); E('BVC ' + y + 'V'); E('EOR #$80'); label(y + 'V');
        if (o === '<' || o === '>') { E('BMI ' + y); E('JMP ' + no); } else { E('BPL ' + y); E('JMP ' + no); }
        label(y); return; }
      if (isVar(n)) { const v = V(n, n.name), l = L(); E('LDA ' + v); E('ORA ' + v + '+1'); E('BNE ' + l); E('JMP ' + no); label(l); return; }
      if (isRomt(n) && !isNum(n.property) && romt[n.object.name].data.length <= 256) { const l = L(); E('LDA ' + romY(n)); E('BNE ' + l); E('JMP ' + no); label(l); return; }
      if (n.type === 'MemberExpression' && simple(n) && isVar(n.property)) { const v = V(n, n.object.name), l = L(); idxX(n.property); E('LDA ' + v + ',X'); E('ORA ' + v + '+1,X'); E('BNE ' + l); E('JMP ' + no); label(l); return; }
      ev(n); const l = L(); E('LDA R0'); E('ORA R0+1'); E('BNE ' + l); E('JMP ' + no); label(l); };
    function st(n) {
      switch (n.type) {
        case 'EmptyStatement': return;
        case 'BlockStatement': return n.body.forEach(st);
        case 'ExpressionStatement': {
          const c = n.expression;
          if (c.type === 'CallExpression') { const f = name(c.callee);
            if (f === 'sprite.set') return setTile(c, 0x1000); if (f === 'tile.set') return setTile(c, 0);
            if (f === 'palette.bg' || f === 'palette.sprite') { const a = c.arguments[0]; if (!a || a.type !== 'ArrayExpression' || a.elements.length > 16) err(c, '色は [ ] で 16 個まで'); a.elements.forEach((e, i) => { pal[(f === 'palette.bg' ? 0 : 16) + i] = num(e, e.value) & 63; }); return; } }
          // 変数への 代入・++・-- (右が 数か 変数) は R0 を 通さない
          { let t = null, o = null, r = null;
            if (c.type === 'UpdateExpression') { t = c.argument; o = c.operator[0]; r = { type: 'Literal', value: 1 }; }
            else if (c.type === 'AssignmentExpression' && ['=', '+=', '-=', '&=', '|=', '^='].includes(c.operator)) { t = c.left; o = c.operator === '=' ? '=' : c.operator[0]; r = c.right; }
            if (t && isVar(t) && o === '=' && simple(r)) { evTo(r, V(t, t.name)); return; }
            if (t && isVar(t) && (isNum(r) || isVar(r))) { const v = V(t, t.name), [lo, hi] = opnd(r);
              if (o === '=') { E('LDA ' + lo); E('STA ' + v); E('LDA ' + hi); E('STA ' + v + '+1'); return; }
              if (o === '+' && isNum(r) && numOf(r) === 1) { const l = L(); E('INC ' + v); E('BNE ' + l); E('INC ' + v + '+1'); label(l); return; }
              const op = { '+': 'ADC', '-': 'SBC', '&': 'AND', '|': 'ORA', '^': 'EOR' }[o]; if (o === '+') E('CLC'); if (o === '-') E('SEC');
              E('LDA ' + v); E(op + ' ' + lo); E('STA ' + v); E('LDA ' + v + '+1'); E(op + ' ' + hi); E('STA ' + v + '+1'); return; } }
          return ev(c); }
        case 'VariableDeclaration': for (const d of n.declarations) {
          if (d.id.type !== 'Identifier') err(d, 'この 書き方は 使えません');
          const i = d.init;
          if (romt[d.id.name] && i && i.type === 'CallExpression' && i.callee.name === 'bytes') { if (fn) err(d, 'bytes は いちばん 外で 作ります'); continue; }
          if (i && i.type === 'ArrayExpression') { const k = fn + '.' + d.id.name, len = i.elements.length; if (len < 1 || len > 127) err(d, '配列は 1〜127 個です'); alloc(k, len); arrs[k] = len; const v = 'V' + vars[k].toString(16); i.elements.forEach((e, j) => { ev(e); E('LDA R0'); E('STA ' + v + '+' + j * 2); E('LDA R0+1'); E('STA ' + v + '+' + (j * 2 + 1)); }); continue; }
          const m = i && i.type === 'CallExpression' && i.callee.type === 'MemberExpression' && i.callee.property.name === 'fill' && i.callee.object.type === 'NewExpression' && i.callee.object.callee.name === 'Array';
          if (m) { const len = i.callee.object.arguments[0] && i.callee.object.arguments[0].value, k = fn + '.' + d.id.name; if (!(len >= 1 && len <= 127)) err(d, '配列は 1〜127 個です'); alloc(k, len); arrs[k] = len; const v = 'V' + vars[k].toString(16), l = L(); ev(i.arguments[0] || { type: 'Literal', value: 0 }); E('LDX #0'); label(l); E('LDA R0'); E('STA ' + v + ',X'); E('LDA R0+1'); E('STA ' + v + '+1,X'); E('INX'); E('INX'); E('CPX #' + len * 2); E('BNE ' + l); continue; }
          const v = decl(d.id.name); if (i) { ev(i); E('LDA R0'); E('STA ' + v); E('LDA R0+1'); E('STA ' + v + '+1'); } }
          return;
        case 'IfStatement': { const a = L(), b = L(); test(n.test, a); st(n.consequent); if (n.alternate) { E('JMP ' + b); label(a); st(n.alternate); label(b); } else label(a); return; }
        case 'WhileStatement': { const a = L(), b = L(); label(a); test(n.test, b); loops.push([b, a]); st(n.body); loops.pop(); E('JMP ' + a); label(b); return; }
        case 'DoWhileStatement': { const a = L(), b = L(), c = L(); label(a); loops.push([b, c]); st(n.body); loops.pop(); label(c); test(n.test, b); E('JMP ' + a); label(b); return; }
        case 'ForStatement': { const a = L(), b = L(), c = L(); if (n.init) n.init.type === 'VariableDeclaration' ? st(n.init) : ev(n.init); label(a); if (n.test) test(n.test, b); loops.push([b, c]); st(n.body); loops.pop(); label(c); if (n.update) ev(n.update); E('JMP ' + a); label(b); return; }
        case 'BreakStatement': if (!loops.length) err(n, 'break は ループの 中で 使います'); return E('JMP ' + loops[loops.length - 1][0]);
        case 'ContinueStatement': if (!loops.length) err(n, 'continue は ループの 中で 使います'); return E('JMP ' + loops[loops.length - 1][1]);
        case 'ReturnStatement': if (n.argument) ev(n.argument); return E('RTS');
        case 'FunctionDeclaration': return;
        default: err(n, 'この 書き方は 使えません (' + n.type + ')');
      }
    }
    // プラグインに わたす 道具。c.my は プラグイン ごとの 入れもの (1 回の build の あいだ だけ)
    const utext = s => utexts.push([...new TextEncoder().encode(s)]) - 1;
    const tools = { E, L, label, ev, lit, push, popTo, err, args, evTo, num, isNum, isVar, numOf, text: utext, bytes: b => utexts.push(b) - 1, src, env,
      isStr: x => x.type === 'Literal' && typeof x.value === 'string' };
    const pctx = new Map(); plugins.forEach(p => { const c = Object.assign(Object.create(tools), { my: {}, plugin: p }); pctx.set(p, c); if (p.setup) p.setup(c); });
    const hook = (h, ...x) => plugins.forEach(p => { if (p[h]) p[h](pctx.get(p), ...x); });
    // bgm の 4 つめから 先を 受けもつ プラグイン (さいごの ひとつ)
    let pbgm = null; plugins.forEach(p => { if (p.bgm) pbgm = { p, c: pctx.get(p) }; });
    // 関数: 引数は 決まった 場所に 置く (自分自身は 呼べない)
    // ROM の バイト表: いちばん 外で const 名前 = bytes("0a0b…") (16 進) か bytes([1, 2, …])。名前[i] で 0〜255 を 読む (書けない)。メモリを 使わない
    for (const n of ast.body) if (n.type === 'VariableDeclaration') for (const d of n.declarations) { const i = d.init;
      if (!i || i.type !== 'CallExpression' || i.callee.type !== 'Identifier' || i.callee.name !== 'bytes') continue;
      const a = i.arguments[0]; let data;
      if (a && a.type === 'Literal' && typeof a.value === 'string' && /^([0-9a-fA-F]{2})*$/.test(a.value)) data = a.value.match(/../g) ? a.value.match(/../g).map(h => parseInt(h, 16)) : [];
      else if (a && a.type === 'ArrayExpression') data = a.elements.map(e => { if (!e || e.type !== 'Literal' || !Number.isInteger(e.value) || e.value < 0 || e.value > 255) err(e || d, 'bytes の 中は 0〜255 の 数です'); return e.value; });
      else err(d, 'bytes("0a0b…") か bytes([1, 2, …]) と 書きます');
      if (!data.length) err(d, 'bytes が からっぽです');
      romt[d.id.name] = { id: Object.keys(romt).length, data }; }
    for (const n of ast.body) if (n.type === 'FunctionDeclaration') { const f = n.id.name; fn = f; funcs[f] = { node: n, params: n.params.map(p => { if (p.type !== 'Identifier') err(p, '引数は 名前だけ'); return decl(p.name); }) }; fn = ''; }
    label('MAIN'); hook('main'); ast.body.forEach(st); E('RTS');
    for (const f in funcs) { fn = f; label('F_' + f); st(funcs[f].node.body); E('RTS'); } fn = '';
    const per = (div) => Array.from({ length: 96 }, (_, k) => Math.max(8, Math.min(2047, Math.round(1789773 / (div * 440 * Math.pow(2, (k - 57) / 12)) - 1))));
    const p16 = per(16), p32 = per(32), chunk = (nm, a) => { const o = []; for (let k = 0; k < a.length; k += 16) o.push((k ? '' : nm + ':') + ' .byte ' + a.slice(k, k + 16).join(',')); return o; };
    // $3F10・$3F14・$3F18・$3F1C は $3F00・$3F04・$3F08・$3F0C と 同じ 場所 (ハードの きまり)。あとから 書く スプライト側で 背景の 色を 上書き しない ように そろえる
    for (let k = 0; k < 16; k += 4) pal[16 + k] = pal[k];
    const tail = [].concat(chunk('PERL', p16.map(v => v & 255)), chunk('PERH', p16.map(v => v >> 8 | 8)), chunk('TRL', p32.map(v => v & 255)), chunk('TRH', p32.map(v => v >> 8 | 8)),
      ...tracks.map((t, k) => chunk('M' + k, t)), ...Object.values(romt).map(r => chunk('D' + r.id, r.data)), ['PALDATA: .byte ' + pal.join(',')]).concat(strs.map((s, i) => 'S' + i + ': .byte ' + s.concat(0).join(','))).concat(...utexts.map((u, i) => chunk('U' + i, u.concat(0))), pcs.map((t, i) => 'PC' + i + ': .byte ' + t.join(',')));
    // 4 つめから 先の パートの 入り口 (カーネルの MUSIC が ここへ 飛ぶ): MSX 音を 出す・XOFF 止める・XSTOP ぜんぶ 止める。
    // ふつうは 何も しない。プラグインの kernel(c, 行) が 行を かえたり 足したり できる。NTOP は いちばん 上の パートの 番号
    let X = ['MSX: JMP MSND', 'XOFF: RTS', 'XSTOP: RTS'], ntop = 2;
    plugins.forEach(p => { if (p.kernel) X = p.kernel(pctx.get(p), X); if (p.ntop) ntop = p.ntop(pctx.get(p), ntop); });
    tail.unshift(...X);
    const defs = Object.values(vars).map(a => 'V' + a.toString(16) + ' = $' + a.toString(16)).concat('NTOP = ' + ntop);
    peep(out);
    if (opUsed) { const o = env.opening, b = s => typeof s === 'string' ? (typeof atob === 'function' ? Uint8Array.from(atob(s), c => c.charCodeAt(0)) : new Uint8Array(Buffer.from(s, 'base64'))) : s;
      const nt = [...b(o.nt)], pal = o.pal.slice(0, 16); while (pal.length < 16) pal.push(0x0F);
      // 1 行 ずつ「何こ・タイル」の くりかえし (0 で おわり)。OPRO は 行の 始まり
      const rows = []; for (let y = 0; y < 30; y++) { const r = []; for (let x = 0; x < 32;) { const t = nt[y * 32 + x]; let k = 1; while (x + k < 32 && nt[y * 32 + x + k] === t) k++; r.push(k, t); x += k; } r.push(0); rows.push(r); }
      tail.push('OPB = ' + Math.max(0, opBlank()), 'OPRO: .word ' + rows.map((_, y) => 'OPR' + y).join(','), ...rows.map((r, y) => 'OPR' + y + ': .byte ' + r.join(',')), ...chunk('OPAT', nt.slice(960, 1024)), 'OPPAL: .byte ' + pal.concat(pal).join(','), 'CNTB: .byte 0,1', ...OPENING_ASM.split('\n')); }
    const text = defs.join('\n') + KERNEL + out.join('\n') + '\n' + tail.join('\n') + '\nPEND:\n.org $FFFA\n.word NMI, RESET, IRQ\n';
    // hud: 区切りの 線 (背景 $FF の 下の 行) と、スプライト 0 用の 絵 ($FF の 上の 行)
    if (hudUsed) { chr[0xFF * 16 + 7] = 0xFF; chr[0x1000 + 0xFF * 16] = 0xFF; chr[0x1000 + 0xFF * 16 + 8] = 0xFF; }
    const r = asm(text, { chr });
    if (maxUser > nextCh) throw new Error('タイルと 字が 多すぎます (合わせて 240 まで)');
    if (r.sym.PEND > 0xFFFA || r.sym.PALDATA + 32 + strs.reduce((t, x) => t + x.length + 1, 0) + utexts.reduce((t, x) => t + x.length + 1, 0) > 0xFFFA) throw new Error('プログラムが 大きすぎます');
    // 絵 (CHR) は CHR-ROM (8 KB) に。プログラムは $8000〜 の 32 KB ぜんぶ 使える (2026-12-11 から。前は CHR-RAM で $A000〜)
    // オープニングが ある ときは CNROM (mapper 3): CHR の 2 ばんめ (オープニング中だけ) の 背景側に その 絵
    const nb = opUsed ? 2 : 1, rom = new Uint8Array(16 + 32768 + 8192 * nb); rom.set([0x4E, 0x45, 0x53, 0x1A, 2, nb, opUsed ? 0x31 : 1, 0]); rom.set(r.mem.subarray(0x8000, 0x10000), 16); rom.set(chr, 16 + 32768);
    if (opUsed) { const o = env.opening, c2 = typeof o.chr === 'string' ? (typeof atob === 'function' ? Uint8Array.from(atob(o.chr), c => c.charCodeAt(0)) : new Uint8Array(Buffer.from(o.chr, 'base64'))) : o.chr;
      rom.set(c2.subarray(0, 4096), 16 + 32768 + 8192); rom.set(chr.subarray(4096, 8192), 16 + 32768 + 8192 + 4096); }
    return { rom, asm: text, vars: (next - 0x400) / 2, code: r.sym.MSX - r.sym.MAIN, music: r.sym.PALDATA - r.sym.PERL - 384 };
  }
  const api = { build, register, plugins: known };
  root.JS_to_6502 = api;
  if (typeof module !== 'undefined') module.exports = api;
})(typeof self !== 'undefined' ? self : this);
