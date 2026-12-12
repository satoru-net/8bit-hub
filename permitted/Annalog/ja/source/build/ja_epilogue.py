#!/usr/bin/env python3
# エンディングと スタッフの 画面の 訳 (日本語版)。走らせると つぎの 3 つを 作る:
#   src/tiles/font_boss_ja.ahi   ボスの 紹介の かな (CHR0C、$c0-)
#   src/tiles/font_staff_ja.ahi  見出しと 記録の かな (CHR08、$80-。$ad-$af は 元の % と (C) の 場所)
#   src/epilogue_ja.asm          表示の データ
# だく点は 1 文字ぶん 使う。字形は 美咲ゴシック第2。
import json, os, unicodedata
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
FONT = json.load(open('build/misaki8.json', encoding='utf-8'))
BOSS = [  # (説明, 名前, 元の 英語)
    ('にくを たべる しょくぶつ', 'ポリクロプス', 'Carnivorous Overgrowth / POLYCLOPS'),
    ('へんいした かいぶつ', 'アウトブレイク', 'Mutant Abomination / OUTBREAK'),
    ('はかに ひそむ まもの', 'ドゥームゲイズ', 'Cryptic Fiend / DOOMGAZE'),
    ('ようがん うまれの クモ', 'パイロフュージ', 'Lavaborn Spider / PYROFUGE'),
    ('きょだいな ミミズ', 'ソルトワーム', 'Gargantuan Annelid / SALTWYRM'),
    ('ちゅうに うく にまいがい', 'ボムシェル', 'Antigravity Bivalve / BOMBSHELL'),
    ('わすれられた ぼうれい', 'アルダ エゴ', 'Forgotten Phantom / ALDA EGO'),
    ('くっしない しょうぐん', 'おさ グロンタ', 'Defiant Warlord / CHIEF GRONTA'),
]
SUPER = (9, 'スーパー しえんしゃ', 'SUPER BACKERS')
HEAD = {  # 場面: (行, 訳, 元の 英語)。人の 名前は 元の まま
    'Credit1': (14, 'デザインと プログラム', 'DESIGN/PROGRAMMING'),
    'Credit2': (13, 'おんがく', 'MUSIC'),
    'Credit3': (12, 'ついかの えと デザイン', 'ADDITIONAL ART/DESIGN'),
    'Credit4': (10, 'ベータばんの かんそう', 'BETA FEEDBACK'),
    'Credit5': SUPER, 'Credit6': SUPER, 'Credit7': SUPER, 'Credit8': SUPER,
    'Credit9': (12, 'スペシャル サンクス', 'SPECIAL THANKS'),
    'Credit10': (14, 'はつばい', 'PUBLISHED BY'),
}
STATS = [  # (行, 左の 列, 幅, 訳, 元の 英語)。数字の 場所は 元の まま
    (15, 8, 12, 'たっせいりつ:', 'Completion:'),
    (17, 8, 10, 'たおれた かず:', 'Deaths:'),
    (19, 8, 6, 'タイム:', 'Time:'),
]
END = (23, 'スタートを おして ください', 'PRESS START')
STAFF = {  # 題名の メニューの「スタッフ」の 画面
    'Published': ('はつばい:', 'PUBLISHED BY:'),
    'Music': ('おんがく:', 'MUSIC:'),
    'Assets': ('クリエイティブ コモンズ そざい', 'CREATIVE COMMONS ASSETS:'),
    'Thanks': ('あそんで くれて ありがとう!', 'Thanks for playing!'),
}
FIXED = {' ': 0x00, '!': 0x41, ':': 0x44}  # 元の 字の タイル
def split(t):
    return unicodedata.normalize('NFD', t).replace('゙', '゛').replace('゚', '゜')
class Font:
    def __init__(self, base, holes=()):
        self.base, self.ids, self.free = base, {}, [i for i in range(64) if i not in holes]
    def enc(self, t):
        out = []
        for c in split(t):
            if c in FIXED: out.append(FIXED[c]); continue
            if c not in self.ids: self.ids[c] = self.free.pop(0)
            out.append(self.base + self.ids[c])
        return out
    def write(self, path, extra={}):
        blank = '\n'.join(['00000000'] * 8); im = [blank] * 64
        for c, i in self.ids.items():
            im[i] = '\n'.join(''.join('3' if row >> (7 - x) & 1 else '0' for x in range(8)) for row in FONT[c])
        for i, t in extra.items(): im[i] = t
        h, p = open('src/tiles/font_upper.ahi').read().split('\n\n')[:2]
        assert 'i64' in h.split()
        open(path, 'w').write('\n\n'.join([h, p] + im) + '\n')
def ahi(name): return open('src/tiles/%s.ahi' % name).read().rstrip('\n').split('\n\n')[2:]
def by(b): return '.byte ' + ', '.join('$%02x' % x for x in b)
def center(b, w=32): l = (w - len(b)) // 2; return [0] * l + b + [0] * (w - l - len(b))
def xfer(row, col, b): return ['    d_xfer_header kPpuCtrlFlagsHorz, Ppu_Nametable0_sName + kScreenWidthTiles * %d + %d' % (row, col), '    .byte %d' % len(b), '    ' + by(b)]
# 人の 名前の “ ” é ï ( ) などは core_pipes2 ($90-$9f) の 中に ある。場所を あけて 写す
NAME_MARKS = (0x16, 0x17, 0x18, 0x19, 0x1d, 0x1e, 0x1f)
HOLES = NAME_MARKS + (0x2d, 0x2e, 0x2f)
boss, staff = Font(0xc0), Font(0x80, HOLES)
names = ['Title', 'Credit1']
for i in range(1, 9): names += ['Boss%d' % i] + (['Credit%d' % (i + 1)] if i < 8 else [])
names += ['Dedication', 'Credit9', 'Credit10']
body, kind, ptr = [], [], []
for n in names:
    if n.startswith('Boss'):
        d, m, e = BOSS[int(n[4:]) - 1]; rows = [(9, boss.enc(d)), (20, boss.enc(m))]; kind.append('kJaFontBoss')
    elif n in HEAD:
        r, t, e = HEAD[n]; rows = [(r, staff.enc(t))]; kind.append('kJaFontStaff')
    else: kind.append('kJaFontNone'); ptr.append('0'); continue   # ANNALOG と 献辞 (人の 名前の しゃれ) は 元の まま
    ptr.append('_%s_sXfer' % n); body += ['_%s_sXfer:  ; "%s"' % (n, e)]
    for r, b in rows: body += xfer(r, 0, center(b))
    body += ['    d_xfer_terminator']
stats = []
for r, c, w, t, e in STATS:
    b = staff.enc(t); stats += ['    ;; "%s"' % e] + xfer(r, c, b + [0] * (w - len(b)))
b = staff.enc(END[1]); l = (32 - 2 - len(b) + 1) // 2
stats += ['    ;; "%s"' % END[2]] + xfer(END[0], 0, [0x7b] * l + [0] + b + [0] + [0x7b] * (32 - 2 - l - len(b)))
def pack(b, w=26):
    b = center(b, w); out = []; n = 0
    for x in b + [None]:
        if x == 0: n += 1; continue
        if n: out.append(0xc0 | n); n = 0
        if x is not None: out.append(x)
    return out
macros = []
for n, (t, e) in STAFF.items(): macros += ['.MACRO d_staff_ja_%s  ; "%s"' % (n.lower(), e), '    ' + by(pack(staff.enc(t))), '.ENDMACRO']
RULE = ';;;' + '=' * 73 + ';;;'
LIC = open('src/credits.asm').read().split('\n\n')[0]
gen = ';;; (Japanese version) Generated by build/ja_epilogue.py.  Do not edit by hand.'
open('src/staff_ja.inc', 'w').write('\n'.join([LIC, '', gen, '', ';;; Packed text rows for DataA_Pause_CreditsTextJa.'] + macros + ['', RULE]) + '\n')
open('src/epilogue_ja.asm', 'w').write('\n'.join([LIC, '', gen, '''
.INCLUDE "charmap.inc"
.INCLUDE "macros.inc"
.INCLUDE "mmc3.inc"
.INCLUDE "ppu.inc"

.IMPORT Func_DirectPpuTransfer
.IMPORT Ppu_ChrBgFontBossJa
.IMPORT Ppu_ChrBgFontStaffJa
.IMPORT Ppu_ChrBgTitle
.IMPORTZP Zp_LangWhole_u8

''' + RULE + '''

;;; Which kana font (if any) an epilogue scene needs.
kJaFontNone  = 0
kJaFontBoss  = 1  ; Ppu_ChrBgFontBossJa in CHR0C
kJaFontStaff = 2  ; Ppu_ChrBgFontStaffJa in CHR08

''' + RULE + '''

.SEGMENT "PRGA_Epilogue"

;;; If the game is set to Japanese, draws the Japanese text for an epilogue
;;; scene over the original English text, and sets the CHR bank it needs.
;;; Otherwise, does nothing.
;;; @prereq Rendering is disabled.
;;; @param X The eEpiScene value.
.EXPORT FuncA_Epilogue_DrawSceneJa
.PROC FuncA_Epilogue_DrawSceneJa
    bit Zp_LangWhole_u8
    bmi @done
    lda _Font_u8_arr, x
    beq @done
    .assert kJaFontNone = 0, error
    cmp #kJaFontBoss
    bne @staff
    main_chr0c_bank Ppu_ChrBgFontBossJa
    jmp @transfer
    @staff:
    main_chr08_bank Ppu_ChrBgFontStaffJa
    @transfer:
    lda _Transfer_sXfer_ptr_0_arr, x
    ldy _Transfer_sXfer_ptr_1_arr, x
    stya T1T0
    ldax T1T0  ; param: data pointer
    jmp Func_DirectPpuTransfer
    @done:
    rts
;; These tables are indexed by eEpiScene (see src/epilogue.asm).
_Font_u8_arr:'''] + ['    .byte %-12s ; %s' % (k, n) for k, n in zip(kind, names)]
 + ['    .assert * - _Font_u8_arr = %d, error' % len(names), '_Transfer_sXfer_ptr_0_arr:'] + ['    .byte <%s' % p for p in ptr]
 + ['_Transfer_sXfer_ptr_1_arr:'] + ['    .byte >%s' % p for p in ptr] + body + ['''.ENDPROC

;;; Sets the CHR08 bank for the post-game stats screen.  If the game is set to
;;; Japanese, also draws the Japanese labels over the original English ones.
;;; @prereq Rendering is disabled.
.EXPORT FuncA_Epilogue_DrawStatsJa
.PROC FuncA_Epilogue_DrawStatsJa
    main_chr08_bank Ppu_ChrBgTitle
    bit Zp_LangWhole_u8
    bmi @done
    main_chr08_bank Ppu_ChrBgFontStaffJa
    ldax #_Transfer_sXfer  ; param: data pointer
    jmp Func_DirectPpuTransfer
    @done:
    rts
_Transfer_sXfer:'''] + stats + ['    d_xfer_terminator', '.ENDPROC', '', RULE]) + '\n')
boss.write('src/tiles/font_boss_ja.ahi')
pc, cr = ahi('font_percent')[0], ahi('font_copyright')[0].split('\n')   # (C) は 横 16 の 絵
pipes = ahi('core_pipes2'); assert len(pipes) == 16
staff.write('src/tiles/font_staff_ja.ahi', {**{i: pipes[i - 0x10] for i in NAME_MARKS}, 0x2d: pc, 0x2e: '\n'.join(r[:8] for r in cr), 0x2f: '\n'.join(r[8:] for r in cr)})
print('boss', len(boss.ids), 'staff', len(staff.ids))
