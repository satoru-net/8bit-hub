#!/usr/bin/env python3
# ZorchenRunner: JSNES で ゲームが 8 秒 ほどで 止まる 件の 直し (ROM パッチ)
# Fix for ZorchenRunner freezing ~8 s into the first game on JSNES (ROM patch).
#
#   python3 fix/runner_fix.py            -> fix/runner_fix.nes (英語) と fix/runner_ja_fix.nes (日本語)
#
# 原因 / Cause:
#   題の 画面から ゲームへの 切りかえ (title_trans.asm) は、横ミラー の まま $2800 に 書いた
#   ネームテーブル B (空の まち・地面の 最初の 2 列・属性) を、たてミラーに 切りかえた あと $2400 として
#   使う。実機では 同じ メモリ (CIRAM B) なので 問題ない。
#   JSNES は ミラーを 切りかえても 中身を 移さない (横では vramMem[$2800]、たてでは vramMem[$2400] に
#   べつべつに 持つ) ので、ゲーム中の B が からっぽ に なる。
#   -> 空の まちの 右半分が 黒、地面の 4 タイル分が 黒い 穴、そして 空の まちが 168 ドット ながれた
#      ところ (ゲーム開始から 504 フレーム) で スプライト 0 の 下に 絵が なくなり、
#      WaitSpriteZero が スプライト0ヒットを 永遠に 待って 画面が 止まる (音楽だけ 鳴りつづける)。
#   The title->game transition draws nametable B under horizontal mirroring at $2800 and then uses it
#   as $2400 after switching to vertical mirroring. Same physical CIRAM on hardware; JSNES keeps the two
#   views in separate memory, so B is empty in game: right half of the skyline is black, a 4-tile black
#   "hole" in the first screen of the street, and when the skyline has scrolled 168 px (frame 504 of play)
#   there is no background under sprite 0, the sprite-0-hit wait in WaitSpriteZero never ends and the
#   game freezes (music keeps playing).
#
# 直し / Fix:
#   移りかわりの 最後の 段 (画面が 下に スクロール して いる だけの 約 34 フレーム) の NMI で、
#   毎フレーム 32 バイトずつ、横ミラーで $2800 から 読み、たてミラーに して $2400 に 同じ 値を 書き、
#   横ミラーに もどす (32 回で 1 KB ぜんぶ)。実機では 同じ メモリに 同じ 値を 書き直す だけ なので
#   見た目・動きは かわらない。新しい コードは 固定バンクの 空き $FE00〜、作業用 RAM は 使って いない
#   $0700〜$0720。
#   In the last transition phase (~34 idle NMIs while the screen scrolls), each NMI copies 32 bytes:
#   read from $2800 (horizontal), switch to vertical, write the same bytes to $2400, switch back.
#   32 NMIs copy the whole 1 KB. On hardware this rewrites CIRAM B with its own contents (no-op).
import hashlib, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = {
    'en': (os.path.join(HERE, '..', 'original', 'runner.nes'), '1b208eb0cd261f343aedb36210a54c6a',
           os.path.join(HERE, 'runner_fix.nes')),
    'ja': (os.path.join(HERE, '..', 'ja', 'runner_ja.nes'), 'dbafa6c0f9fef4ab69ede0fb9d87a47f',
           os.path.join(HERE, 'runner_ja_fix.nes')),
}

def fix(a): return 16 + 3 * 0x4000 + (a - 0xC000)      # 固定バンク の アドレス -> ファイル位置

LOAD_FRAME_SUB = 0xC761      # LoadFrameSubPointer
NMI_END = 0xC53F             # Title_Trans_NMI_End
MMC1_VERT, MMC1_HORIZ = 0xC0CE, 0xC0D3
JSR_AT = 0xC535              # Title_GameTrans の jsr LoadFrameSubPointer
NMI_TAB8 = 0xC79A + 2 * 8    # NMISubHandlers[8] (最後の 段: 画面を スクロール する だけ)
BASE = 0xFE00
BUF, IDX = 0x0700, 0x0720
PPU_CTRL_HORIZ = 0x90

def lo(a): return a & 0xFF
def hi(a): return a >> 8

def build():
    # 写す 順: 0〜20 行め (画面に 出る 所)、属性、21〜29 行め
    chunks = [0x2800 + 32 * r for r in range(21)] + [0x2BC0, 0x2BE0] + [0x2800 + 32 * r for r in range(21, 30)]
    assert len(chunks) == 32 and sorted(chunks) == [0x2800 + 32 * i for i in range(32)]
    c = bytearray()
    init = BASE + len(c)                                         # InitCopy:
    c += bytes([0xA9, 0x00, 0x8D, lo(IDX), hi(IDX)])             #   lda #0 / sta IDX
    c += bytes([0x4C, lo(LOAD_FRAME_SUB), hi(LOAD_FRAME_SUB)])   #   jmp LoadFrameSubPointer
    nmi = BASE + len(c)                                          # CopyB_NMI:
    c += bytes([0xAE, lo(IDX), hi(IDX)])                         #   ldx IDX
    c += bytes([0xE0, 32])                                       #   cpx #32
    p_bcs = len(c); c += bytes([0xB0, 0])                        #   bcs done
    c += bytes([0xA9, PPU_CTRL_HORIZ, 0x8D, 0x00, 0x20])         #   lda #PPU_CTRL_HORIZ / sta $2000 (+1 ずつ)
    c += bytes([0x2C, 0x02, 0x20])                               #   bit $2002
    p_hi1 = len(c); c += bytes([0xBD, 0, 0, 0x8D, 0x06, 0x20])   #   lda HI,x / sta $2006
    p_lo1 = len(c); c += bytes([0xBD, 0, 0, 0x8D, 0x06, 0x20])   #   lda LO,x / sta $2006
    c += bytes([0xAD, 0x07, 0x20])                               #   lda $2007 (よみ すて)
    c += bytes([0xA0, 0x00])                                     #   ldy #0
    rd = len(c)
    c += bytes([0xAD, 0x07, 0x20, 0x99, lo(BUF), hi(BUF), 0xC8, 0xC0, 32])   # lda $2007 / sta BUF,y / iny / cpy #32
    c += bytes([0xD0, (rd - (len(c) + 2)) & 0xFF])               #   bne rd
    c += bytes([0x20, lo(MMC1_VERT), hi(MMC1_VERT)])             #   jsr MMC1_Setup_Vert
    p_hi2 = len(c); c += bytes([0xBD, 0, 0, 0x49, 0x0C, 0x8D, 0x06, 0x20])  # lda HI,x / eor #$0C ($28->$24) / sta $2006
    p_lo2 = len(c); c += bytes([0xBD, 0, 0, 0x8D, 0x06, 0x20])   #   lda LO,x / sta $2006
    c += bytes([0xA0, 0x00])                                     #   ldy #0
    wr = len(c)
    c += bytes([0xB9, lo(BUF), hi(BUF), 0x8D, 0x07, 0x20, 0xC8, 0xC0, 32])   # lda BUF,y / sta $2007 / iny / cpy #32
    c += bytes([0xD0, (wr - (len(c) + 2)) & 0xFF])               #   bne wr
    c += bytes([0x20, lo(MMC1_HORIZ), hi(MMC1_HORIZ)])           #   jsr MMC1_Setup_Horiz
    c += bytes([0xEE, lo(IDX), hi(IDX)])                         #   inc IDX
    done = len(c)
    c[p_bcs + 1] = done - (p_bcs + 2)
    c += bytes([0x4C, lo(NMI_END), hi(NMI_END)])                 # done: jmp Title_Trans_NMI_End
    th = BASE + len(c); c += bytes(hi(a) for a in chunks)
    tl = BASE + len(c); c += bytes(lo(a) for a in chunks)
    for p, t in ((p_hi1, th), (p_hi2, th), (p_lo1, tl), (p_lo2, tl)):
        c[p + 1], c[p + 2] = lo(t), hi(t)
    # ループの 分岐が ページを またがない (サイクルを 読みやすく)
    assert (BASE + rd) >> 8 == (BASE + wr) >> 8 == (BASE + len(c)) >> 8 == hi(BASE)
    return c, init, nmi

def patch(d):
    code, init, nmi = build()
    assert d[fix(JSR_AT):fix(JSR_AT) + 3] == bytes([0x20, lo(LOAD_FRAME_SUB), hi(LOAD_FRAME_SUB)])
    assert d[fix(NMI_TAB8):fix(NMI_TAB8) + 2] == bytes([lo(NMI_END), hi(NMI_END)])
    assert d[fix(BASE):fix(BASE) + len(code)] == b'\xff' * len(code), '空きでは ない'
    d[fix(JSR_AT) + 1], d[fix(JSR_AT) + 2] = lo(init), hi(init)
    d[fix(NMI_TAB8)], d[fix(NMI_TAB8) + 1] = lo(nmi), hi(nmi)
    d[fix(BASE):fix(BASE) + len(code)] = code
    return len(code)

if __name__ == '__main__':
    for k, (src, md5, out) in SRC.items():
        d = bytearray(open(src, 'rb').read())
        assert hashlib.md5(d).hexdigest() == md5, (src, 'md5 が ちがう')
        n = patch(d)
        open(out, 'wb').write(d)
        print(k, os.path.relpath(out, HERE), hashlib.md5(d).hexdigest(), '(%d bytes at $%04X)' % (n, BASE))
