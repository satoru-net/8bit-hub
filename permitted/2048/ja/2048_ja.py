# 2048 (mmuszkow、Unlicense) の 日本語版 (非公式) を、作者の C の ソースから 作る。
# 作者 (Maciek さん) からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 2048_ja.py [out.nes]   (MOD_LANG=en で 英語の 改造版 2048_mod.nes)   (cc65 が 要る。場所は 環境変数 CC65 か /root/basicmag/re8/tools/cc65)
#
# しくみ
#  - ../original/ の ソースを 一時 フォルダに 写して、2048.c と 2048.chr を 書きかえて から cc65 で 作る
#  - 文: はじめの 画面 (BKG0) の 英語 4 行を かなに し、「ひこうしき にほんごばん」を 足す。
#    右の はしに たてに 出る 文 (show_msg) も かなに する。たて書きの「ー」は たての 棒の 字を 使う
#  - かなの 字形 (美咲フォント 8x8、kana8.json) の 置き場: 元は 背景と スプライトが 同じ 前半の CHR を 使う。
#    後ろ半分 (空っぽ) に 前半を 写して 背景だけ そちらを 使い (bank_bg(1))、使わなく なった 英字と 空きの タイルに かなを 置く
#  - 足した 動き: 方向キーを 押すと、タイルが 1 マスずつ すべって から 合わさる (途中が 見える)。
#    合わさる ときは 2 枚が 半分 重なり、1 枚に なって 白く 光り、光った まま 数字が ふえる。
#    新しい カード (NEW) は、カードが 動いて 空いた がわの 盤の 外から すべって 入る。
#    元は 盤が うまるまで クリアに ならなかった ので、2048 が できたら すぐ クリアに する。
#    手数を 数えて 盤の 上に「てすう」と 出す。
#    モード: タイトルで 上下で えらぶ (はじめは HARD) (下に「2048 そろえば」「2048 できるまで」)。EASY は 列の「2048」が そろっても クリア、HARD は 2048 の タイルだけ
#    (HARD では リーチも 列の「2048」も 出さない)。クリアした ところは まわりの 枠ごと スタートを 押すまで 光る。
#    動かした とき (上・下・左・右で ちがう 音) と 合わさった とき (数が 大きいほど 高い 音) に 効果音。
#    前の 回の NEW の しるしは、動かし はじめた ときに 消す。
#    動いて いる カードの 前 (すき間) には、進む 向きの 白い 矢印 (スプライト) を 出す。
#    1 列に「2・空き・4・8」(= 2048)。2・4・8 の カード 3 枚が その 場所に そろうと (2 つめが まだ 空いて いない) 盤の 外に「リーチ」と 出て、その 3 枚の まわりの 枠が 黄・白に 点めつ (2 つめの カードの 上下は 光らない)。2 つめが 空いて 4 つ そろうと 列が 光って 短い 曲 (音楽を 少し 止めて 効果音 7 番で 鳴らす)
#    どこに 動くか・何が 合わさるかは 元の move() の まま (ルールは 変えない)。コードが ふえて 16K に 入らないので 32K (NROM-256) に する
import sys, os, re, json, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, '..', 'original')
# MOD_LANG=en: 同じ 改造の 英語版 (作者の 確認用。文は 元の 英語の まま、かなは 使わない)
EN = os.environ.get('MOD_LANG') == 'en'
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '2048_mod.nes' if EN else '2048_ja.nes'))
CC65 = os.environ.get('CC65', '/root/basicmag/re8/tools/cc65')
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
FONT['｜'] = [0, 16, 16, 16, 16, 16, 16, 0]          # たて書きの「ー」

# はじめの 画面: (行, 文)。行 2・12・17・19 の 英語は 消す
TITLE = [(2, 'この タイルを'), (12, 'つくろう!'), (20, 'スタートで はじめる'), (21, 'セレクトで おとを とめる'), (23, 'ひこうしき にほんごばん')]
CLEAR_ROWS = (2, 12, 17, 19)
# 右の はしに たてに 出る 文 (21 字まで)
MSG = {'YOU LOST  PRESS START': 'おしまい! スタ｜トで もう1かい', 'YOU WON^  PRESS START': 'クリア! スタ｜トで もう1かい'}

ANIM = r"""// ---- 2026-12-11 8BIT-HUB: slide animation (tiles move one cell per step, then merge) ----
// The game rules are unchanged: move() below still decides the result.
// Cell (y, x) of position k on line l, for each direction (k = 0 is the side the tiles move to)
#define CY(d,l,k) (((d)==PAD_LEFT||(d)==PAD_RIGHT) ? (l) : (((d)==PAD_UP) ? (k) : 3-(k)))
#define CX(d,l,k) (((d)==PAD_UP||(d)==PAD_DOWN) ? (l) : (((d)==PAD_LEFT) ? (k) : 3-(k)))
static unsigned char abuf[64];   // 2 cells per frame
static unsigned char az;
static unsigned char scr[MAP_H][MAP_W];   // values now on the screen
static unsigned char disp[MAP_H][MAP_W];  // values to show in this step

void __fastcall__ buf_card(unsigned char tx, unsigned char ty, unsigned char val) {
    static unsigned char k, sprite;
    sprite = val<<2;
    if(val > 7) sprite += 0xA0;
    else if(val > 3) sprite += 0x70;
    else sprite += 0x40;
    addr = NTADR_C(tx, ty);
    for(k=0; k<4; k++) {
        abuf[az++] = MSB(addr)|NT_UPD_HORZ;
        abuf[az++] = LSB(addr);
        abuf[az++] = 4;
        abuf[az++] = sprite;
        abuf[az++] = sprite+1;
        abuf[az++] = sprite+2;
        abuf[az++] = sprite+3;
        sprite += 0x10;
        addr += 32;
    }
}
#define buf_cell(y, x, val) buf_card(4+(x)*6, 4+(y)*6, (val))

// puts back the board lines (from BKG1) in a w x h rect of tiles
void __fastcall__ buf_bkg(unsigned char rx, unsigned char ry, unsigned char w, unsigned char h) {
    static unsigned char i, j;
    for(i=0; i<h; i++) {
        addr = NTADR_C(rx, ry+i);
        abuf[az++] = MSB(addr)|NT_UPD_HORZ;
        abuf[az++] = LSB(addr);
        abuf[az++] = w;
        for(j=0; j<w; j++) abuf[az++] = BKG1[((ry+i)<<5)+rx+j];
    }
}

// palette of one 16x16 block of the attribute table (at = copy of it)
static unsigned char at[64];
void __fastcall__ buf_block(unsigned char bx, unsigned char by, unsigned char pal) {
    static unsigned char idx, sh;
    idx = ((by>>1)<<3)+(bx>>1);
    sh = ((by&1)<<2)|((bx&1)<<1);
    if(pal > 3) pal = (BKG1[960+idx] >> sh) & 3;   // 4 = put the original back
    at[idx] = (at[idx] & (unsigned char)~(3<<sh)) | (pal<<sh);
    addr = 0x2BC0+idx;
    abuf[az++] = MSB(addr);
    abuf[az++] = LSB(addr);
    abuf[az++] = at[idx];
}
// colours of the card at tile (tx, ty): pal 3 = shining white, 0 = normal
void __fastcall__ buf_glow(unsigned char tx, unsigned char ty, unsigned char pal) {
    buf_block(tx>>1, ty>>1, pal);
    buf_block((tx>>1)+1, ty>>1, pal);
    buf_block(tx>>1, (ty>>1)+1, pal);
    buf_block((tx>>1)+1, (ty>>1)+1, pal);
}
static void waitn(unsigned char n) { while(n--) ppu_wait_nmi(); }

void __fastcall__ flush_cells(void) {
    abuf[az] = NT_UPD_EOF;
    set_vram_update(abuf);
    ppu_wait_nmi();
    set_vram_update(NULL);
    az = 0;
}

// draws the cells of disp that differ from scr (2 cells per frame: more does not fit in vblank).
// Cells that get a tile are drawn first, then the cells that become empty, so a tile never seems to vanish
void __fastcall__ draw_disp(void) {
    static unsigned char y, x, n, pass;
    n = 0; az = 0;
    for(pass=0; pass<2; pass++)
        for(y=0; y<MAP_H; y++)
            for(x=0; x<MAP_W; x++)
                if(disp[y][x] != scr[y][x] && (pass ? disp[y][x] == 0 : disp[y][x] != 0)) {
                    buf_cell(y, x, disp[y][x]);
                    scr[y][x] = disp[y][x];
                    if(++n == 2) { flush_cells(); n = 0; }
                }
    if(n) flush_cells();
}

// arrow (sprite) in the gap in front of a moving card at tile (tx, ty), pointing where it goes.
// Sprites 0-31 are the NEW marks, so the arrows use 32 and up. Returns the next sprite id
#define ARROW_R 0xF8
#define ARROW_U 0xF9
#define SPR_ARROW 128
#define SPR_TEXT 192
// sprites 0-191: NEW marks and arrows. Hidden ones go below the screen (y 240)
void __fastcall__ arrows_hide(unsigned char spr) {
    while(spr < SPR_TEXT) spr = oam_spr(0, 240, 0, 0, spr);
}

// moves of this game and the best (fewest) moves of a clear, at the top left (sprites 192-)
static unsigned int nmoves;
// mode: EASY (0) = a "2048" line also clears, HARD (1) = only the 2048 tile clears
static unsigned char hard = 1, line_clear;   // HARD is the default
static const unsigned char TX_EASY[4] = {0x25, 0x21, 0x33, 0x39};   // font tiles = ASCII - 0x20 (1st half of CHR)
static const unsigned char TX_HARD[4] = {0x28, 0x21, 0x32, 0x24};
unsigned char __fastcall__ put_mode(unsigned char x, unsigned char y, unsigned char h, unsigned char pal, unsigned char spr) {
    static unsigned char i;
    for(i=0; i<4; i++) spr = oam_spr(x+i*8, y, h ? TX_HARD[i] : TX_EASY[i], pal, spr);
    return spr;
}
// title: up / down (or left / right) chooses the mode. One frame.
// Under each mode its rule: "20" is background (rows 15, 18), the rest sprites (at most 8 in a line)
static const unsigned char TX_R_EASY[6] = {0x14, 0x18, K_SO, K_RO, K_E, K_BA};          // (20)48 so-ro-e-ba
static const unsigned char TX_R_HARD[7] = {0x14, 0x18, K_DE, K_KI, K_RU, K_MA, K_DE};   // (20)48 de-ki-ru-ma-de
static unsigned char tprev;
void __fastcall__ title_mode(void) {
    static unsigned char k, spr, i;
    k = pad_poll(0) & (PAD_UP|PAD_DOWN|PAD_LEFT|PAD_RIGHT);
    if(k && !tprev) { hard ^= 1; sfx_play(hard ? 1 : 0, 0); }
    tprev = k;
    spr = oam_spr(96, hard ? 135 : 111, 0xF8, 0, 0);
    spr = put_mode(112, 111, 0, hard ? 1 : 0, spr);
    spr = put_mode(112, 135, 1, hard ? 0 : 1, spr);
#ifndef LANG_EN
    for(i=0; i<6; i++) spr = oam_spr(128+i*8, 119, TX_R_EASY[i], 1, spr);
    for(i=0; i<7; i++) spr = oam_spr(128+i*8, 143, TX_R_HARD[i], 1, spr);
#endif
    oam_hide_rest(spr);
    ppu_wait_nmi();
}
static const unsigned char TX_MOVES[3] = {K_TE, K_SU, K_U};
// moves of this game above the board, all sprites (digits of the 1st half of CHR; the 2nd half has kana there)
void __fastcall__ draw_score(void) {
    static unsigned char spr, i, d[4], k, x;
    static unsigned int n;
    spr = SPR_TEXT;
#ifdef LANG_EN
    // "MOVES" is background (row 1, the English letters are still there); only the number is sprites
    n = nmoves; k = 0;
    do { d[k++] = n % 10; n /= 10; } while(n && k < 4);
    x = 72;
    while(k) { spr = oam_spr(x, 7, 0x10 + d[--k], 1, spr); x += 8; }
#else
    for(i=0; i<3; i++) spr = oam_spr(24+i*8, 14, TX_MOVES[i], 1, spr);
    n = nmoves; k = 0;
    do { d[k++] = n % 10; n /= 10; } while(n && k < 4);
    x = 56;
    while(k) { spr = oam_spr(x, 14, 0x10 + d[--k], 1, spr); x += 8; }
#endif
    spr = put_mode(200, 6, hard, 1, spr);   // one line higher than the moves: at most 8 sprites in a line
    oam_hide_rest(spr);
}
unsigned char __fastcall__ arrow_at(signed char tx, signed char ty, unsigned char d, unsigned char spr) {
    static int x, y;
    x = tx*8; y = ty*8;
    if(d == PAD_LEFT) { x -= 9; y += 12; }
    else if(d == PAD_RIGHT) { x += 33; y += 12; }
    else if(d == PAD_UP) { x += 12; y -= 9; }
    else { x += 12; y += 33; }
    if(x < 0 || x > 248 || y < 1 || y > 230) return spr;
    return oam_spr(x, y-1, (d == PAD_LEFT || d == PAD_RIGHT) ? ARROW_R : ARROW_U, (d == PAD_LEFT) ? 0x40 : (d == PAD_DOWN) ? 0x80 : 0, spr);
}

// shows the tiles sliding before move() changes the map. Returns 1 if something was drawn
// (adir is copied to a static first: cc65 read the stack argument from a wrong place in the merge part)
static unsigned char adir;
unsigned char __fastcall__ animate(unsigned char dir0) {
    static unsigned char l, k, v, d, merged, n, a, an, s, maxd, pos;
    static unsigned char asrc[16], adst[16], aval[16], aline[16];
    static unsigned char mline[4], mdst[4], mval[4], mn, mx[4], my[4];
    static signed char ox, oy;
    static unsigned char sp;
    adir = dir0;
    an = 0; maxd = 0; mn = 0;
    for(l=0; l<4; l++) {
        n = 0; d = 0; merged = 0;
        for(k=0; k<4; k++) {
            v = MAP_VAL(map[CY(adir,l,k)][CX(adir,l,k)]);
            if(v) {
                asrc[an] = k; aval[an] = v; aline[an] = l;
                if(!merged && n > 0 && aval[an-1] == v) { adst[an] = adst[an-1]; merged = 1; mline[mn] = l; mdst[mn] = adst[an]; mval[mn] = v; mn++; }
                else adst[an] = d++;
                if(k - adst[an] > maxd) maxd = k - adst[an];
                n++; an++;
            }
        }
    }
    if(maxd == 0) return 0;
    // sound of the move: 0 up, 1 down, 2 left, 3 right
    sfx_play((adir == PAD_UP) ? 0 : (adir == PAD_DOWN) ? 1 : (adir == PAD_LEFT) ? 2 : 3, 0);
    for(l=0; l<MAP_H; l++)
        for(k=0; k<MAP_W; k++)
            scr[l][k] = MAP_VAL(map[l][k]);
    for(s=1; s<=maxd; s++) {
        memfill(disp, 0, MAP_SIZE);
        for(a=0; a<an; a++) {
            pos = (asrc[a] >= adst[a] + s) ? asrc[a] - s : adst[a];
            disp[CY(adir,aline[a],pos)][CX(adir,aline[a],pos)] = aval[a];
        }
        sp = SPR_ARROW;
        for(a=0; a<an; a++)
            if(asrc[a] != adst[a]) {
                pos = (asrc[a] >= adst[a] + s) ? asrc[a] - s : adst[a];
                if(pos != adst[a] || s == 1 || asrc[a] - adst[a] >= s)
                    sp = arrow_at(4+CX(adir,aline[a],pos)*6, 4+CY(adir,aline[a],pos)*6, adir, sp);
            }
        arrows_hide(sp);
        draw_disp();
        waitn(3);   // keep each step on the screen a little
    }
    arrows_hide(SPR_ARROW);
    if(mn == 0) return 1;
    // merge: 1) the card that came is put half on the card that was there (2 cards, one on the other)
    //        2) they become one card that shines  3) the number goes up while it shines  4) normal colour
    ox = (adir == PAD_LEFT) ? 2 : (adir == PAD_RIGHT) ? -2 : 0;
    oy = (adir == PAD_UP) ? 2 : (adir == PAD_DOWN) ? -2 : 0;
    for(a=0; a<mn; a++) { mx[a] = 4+CX(adir,mline[a],mdst[a])*6; my[a] = 4+CY(adir,mline[a],mdst[a])*6; }
    az = 0;
    memcpy(at, BKG1+960, 64);
    for(a=0; a<mn; a++) {
        buf_card(mx[a]+ox, my[a]+oy, mval[a]);
        if(ox > 0) { buf_block((mx[a]+4)>>1, my[a]>>1, 0); buf_block((mx[a]+4)>>1, (my[a]>>1)+1, 0); }
        else if(ox < 0) { buf_block((mx[a]-2)>>1, my[a]>>1, 0); buf_block((mx[a]-2)>>1, (my[a]>>1)+1, 0); }
        else if(oy > 0) { buf_block(mx[a]>>1, (my[a]+4)>>1, 0); buf_block((mx[a]>>1)+1, (my[a]+4)>>1, 0); }
        else { buf_block(mx[a]>>1, (my[a]-2)>>1, 0); buf_block((mx[a]>>1)+1, (my[a]-2)>>1, 0); }
        flush_cells();
    }
    waitn(8);
    for(a=0; a<mn; a++) {
        buf_card(mx[a], my[a], mval[a]);
        if(ox > 0) { buf_block((mx[a]+4)>>1, my[a]>>1, 4); buf_block((mx[a]+4)>>1, (my[a]>>1)+1, 4); }
        else if(ox < 0) { buf_block((mx[a]-2)>>1, my[a]>>1, 4); buf_block((mx[a]-2)>>1, (my[a]>>1)+1, 4); }
        else if(oy > 0) { buf_block(mx[a]>>1, (my[a]+4)>>1, 4); buf_block((mx[a]>>1)+1, (my[a]+4)>>1, 4); }
        else { buf_block(mx[a]>>1, (my[a]-2)>>1, 4); buf_block((mx[a]>>1)+1, (my[a]-2)>>1, 4); }
        if(ox > 0) buf_bkg(mx[a]+4, my[a], 2, 4);
        else if(ox < 0) buf_bkg(mx[a]-2, my[a], 2, 4);
        else if(oy > 0) buf_bkg(mx[a], my[a]+4, 4, 2);
        else buf_bkg(mx[a], my[a]-2, 4, 2);
        flush_cells();
    }
    // sound of the merge: higher for bigger numbers (4: up to 16, 5: up to 256, 6: more)
    v = 0;
    for(a=0; a<mn; a++) if(mval[a] > v) v = mval[a];
    sfx_play((v < 4) ? 4 : (v < 8) ? 5 : 6, 1);
    for(a=0; a<mn; a++) buf_glow(mx[a], my[a], 3);
    flush_cells();
    waitn(6);
    for(a=0; a<mn; a++) {
        buf_card(mx[a], my[a], mval[a]+1);
        if(a & 1) flush_cells();
    }
    if(az) flush_cells();
    waitn(8);
    for(a=0; a<mn; a++) buf_glow(mx[a], my[a], 0);
    flush_cells();
    for(a=0; a<mn; a++) {
        k = CY(adir,mline[a],mdst[a]); v = CX(adir,mline[a],mdst[a]);
        disp[k][v] = scr[k][v] = mval[a]+1;
    }
    return 1;
}

// the new card comes in from outside the board, from the side the cards moved away from.
// The cells on that side of it are empty (the cards were pushed to the other side), so it passes over nothing
void __fastcall__ buf_clip(signed char tx, signed char ty, unsigned char val, unsigned char bkg) {
    static unsigned char r, c0, c1, c, sprite;
    static signed char y;
    sprite = val<<2;
    if(val > 7) sprite += 0xA0;
    else if(val > 3) sprite += 0x70;
    else sprite += 0x40;
    c0 = tx < 0 ? -tx : 0;
    c1 = tx > 28 ? 32 - tx : 4;
    for(r=0; r<4; r++, sprite += 0x10) {
        y = ty + r;
        if(y < 0 || y > 29) continue;
        addr = NTADR_C(tx + c0, y);
        abuf[az++] = MSB(addr)|NT_UPD_HORZ;
        abuf[az++] = LSB(addr);
        abuf[az++] = c1 - c0;
        for(c=c0; c<c1; c++) abuf[az++] = bkg ? BKG1[(y<<5) + tx + c] : sprite + c;
    }
}

void __fastcall__ enter_anim(void) {
    static unsigned char y, x, k, p, v;
    static signed char tx, ty, px, py, cy, cx;
    for(y=0; y<MAP_H; y++)
        for(x=0; x<MAP_W; x++)
            if(MAP_VAL(map[y][x]) && !disp[y][x]) goto found;
    return;
found:
    v = MAP_VAL(map[y][x]);
    k = (adir==PAD_LEFT) ? x : (adir==PAD_RIGHT) ? 3-x : (adir==PAD_UP) ? y : 3-y;
    px = 0; py = 0;
    for(p=4; ; p--) {
        // cell of position p on this line (p = 4 is just outside the board)
        if(adir==PAD_LEFT) { cy = y; cx = p; }
        else if(adir==PAD_RIGHT) { cy = y; cx = 3 - p; }
        else if(adir==PAD_UP) { cy = p; cx = x; }
        else { cy = 3 - p; cx = x; }
        tx = 4 + cx*6; ty = 4 + cy*6;
        az = 0;
        buf_clip(tx, ty, v, 0);
        if(p < 4) {
            if(p == 3) buf_clip(px, py, 0, 1);       // put the outside back
            else buf_card(px, py, 0);                // empty cell
        }
        arrows_hide(arrow_at(tx, ty, adir, SPR_ARROW));
        flush_cells();
        waitn(2);
        px = tx; py = ty;
        if(p == k) break;
    }
    arrows_hide(SPR_ARROW);
    disp[y][x] = scr[y][x] = v;
    prev_map[y][x] = map[y][x];
}

// "2048" in a line: 2, empty, 4, 8 (rows from the left, columns from the top).
// The 3 cards 2, 4, 8 in their places but a card in the empty place = reach: a label outside the board. All 4 = the line shines and a short tune plays
static unsigned char lfull_prev, g_mus = 1;
static const unsigned char PAT[4] = {1, 0, 2, 3};
void __fastcall__ glow_lines(unsigned char lines, unsigned char pal) {
    static unsigned char li, k;
    for(li=0; li<8; li++)
        if(lines & (1<<li)) {
            az = 0;
            for(k=0; k<4; k++) {
                if(li < 4) buf_glow(4+k*6, 4+li*6, pal);
                else buf_glow(4+(li-4)*6, 4+k*6, pal);
            }
            flush_cells();
        }
}
void __fastcall__ set_blk(unsigned char bx, unsigned char by, unsigned char pal) {
    static unsigned char idx, sh;
    idx = ((by>>1)<<3)+(bx>>1);
    sh = ((by&1)<<2)|((bx&1)<<1);
    at[idx] = (at[idx] & (unsigned char)~(3<<sh)) | (pal<<sh);
}
// frame of the cell (x, y): the blocks of board lines around it
void __fastcall__ frame_cell(unsigned char x, unsigned char y) {
    static unsigned char i;
    for(i=0; i<4; i++) { set_blk(1+3*x+i, 1+3*y, 2); set_blk(1+3*x+i, 4+3*y, 2); }
    set_blk(1+3*x, 2+3*y, 2); set_blk(1+3*x, 3+3*y, 2);
    set_blk(4+3*x, 2+3*y, 2); set_blk(4+3*x, 3+3*y, 2);
}
void __fastcall__ check_lines(unsigned char cheer) {
    static unsigned char li, k, m, v, full, r, t, n, f, rm;
    full = 0; rm = 0; az = 0;
    for(li=0; li<8; li++) {
        m = 0; r = 0;
        for(k=0; k<4; k++) {
            v = (li < 4) ? MAP_VAL(map[li][k]) : MAP_VAL(map[k][li-4]);
            if(k == 1) r = (v != 0);          // the "0" place: a card is still there
            else if(v == PAT[k]) m++;         // the 3 cards 2, 4, 8
        }
        if(m == 3 && !r) full |= 1<<li;
        r = (m == 3 && r);                    // reach = the 3 cards are there, only the empty place is missing
        if(hard) { r = 0; full = 0; }         // HARD: no reach, no "2048" line
        if(r) rm |= 1<<li;
        if(li < 4) { addr = NTADR_C(1, 4+li*6); abuf[az++] = MSB(addr)|NT_UPD_VERT; }
        else { addr = NTADR_C(4+(li-4)*6, 28); abuf[az++] = MSB(addr)|NT_UPD_HORZ; }
        abuf[az++] = LSB(addr);
        abuf[az++] = REACH_N;
        for(k=0; k<REACH_N; k++) abuf[az++] = r ? ((li < 4) ? REACH_V[k] : REACH_H[k]) : 0;
        if((li & 3) == 3) flush_cells();
    }
    // frame (board lines) around the 3 cards 2, 4, 8 of the reach lines (not the card in the "0" place):
    // palette 2 (blinks yellow / white in the main loop)
    memcpy(at, BKG1+960, 64);
    for(li=0; li<8; li++)
        if(rm & (1<<li))
            for(k=0; k<4; k++) {
                if(k == 1) continue;
                if(li < 4) frame_cell(k, li); else frame_cell(li-4, k);
            }
    for(k=0; k<2; k++) {
        az = 0;
        addr = 0x2BC0 + k*32;
        abuf[az++] = MSB(addr)|NT_UPD_HORZ;
        abuf[az++] = LSB(addr);
        abuf[az++] = 32;
        for(m=0; m<32; m++) abuf[az++] = at[k*32+m];
        flush_cells();
    }
    t = full & (unsigned char)~lfull_prev;
    lfull_prev = full;
    if(!cheer || !t) return;
    // the tune is sound effect 7 (writing the APU directly here put FamiTone's pulse 1 out of step: music notes went silent)
    music_pause(1);
    sfx_play(7, 1);
    for(n=0; n<4; n++) {
        glow_lines(t, (n == 1) ? 0 : 3);
        waitn(8);
    }
    waitn(6);
    glow_lines(t, 0);
    if(g_mus) music_pause(0);
    if(!hard) line_clear = 1;   // EASY: "2048" in a line = clear (check_state says GAME_WON)
}

// after a clear: the 2048 tile (EASY: also the "2048" line) blinks until START
void __fastcall__ win_glow(void) {
    static unsigned char i, j, n, f, pal, k;
    // the frame (board lines) around the cleared cards: palette 2, blinks yellow / white below
    memcpy(at, BKG1+960, 64);
    for(i=0; i<MAP_H; i++)
        for(j=0; j<MAP_W; j++)
            if(MAP_VAL(map[i][j]) == 11 || (!hard && ((lfull_prev & (1<<i)) || (lfull_prev & (1<<(4+j))))))
                frame_cell(j, i);
    for(k=0; k<2; k++) {
        az = 0;
        addr = 0x2BC0 + k*32;
        abuf[az++] = MSB(addr)|NT_UPD_HORZ;
        abuf[az++] = LSB(addr);
        abuf[az++] = 32;
        for(n=0; n<32; n++) abuf[az++] = at[k*32+n];
        flush_cells();
    }
    f = 0;
    while(!(pad_poll(0) & PAD_START)) {
        pal_col(9, (f & 16) ? 0x28 : 0x30);
        if(!(f & 15)) {
            pal = (f & 16) ? 0 : 3;
            az = 0; n = 0;
            for(i=0; i<MAP_H; i++)
                for(j=0; j<MAP_W; j++)
                    if(MAP_VAL(map[i][j]) == 11 || (!hard && ((lfull_prev & (1<<i)) || (lfull_prev & (1<<(4+j)))))) {
                        buf_glow(4+j*6, 4+i*6, pal);
                        if(++n == 4) { flush_cells(); n = 0; }
                    }
            if(n) flush_cells(); else ppu_wait_nmi();
        } else ppu_wait_nmi();
        f++;
    }
}

// slide, then the real move. The screen now shows disp, so the main loop redraws from there
unsigned char __fastcall__ move_anim(unsigned char dir) {
    static unsigned char shown, ret, i, j;
    // NEW marks of the last move go away as soon as the cards move
    for(i=0; i<MAP_H; i++)
        for(j=0; j<MAP_W; j++)
            map[i][j] &= ~NOTIFY_FLAG;
    arrows_hide(0);   // NEW marks and arrows (not the text)
    shown = animate(dir);
    ret = move(dir);
    if(shown) memcpy(prev_map, disp, MAP_SIZE);
    return ret;
}

"""

work = tempfile.mkdtemp(prefix='2048ja-')
try:
    for f in os.listdir(ORIG):
        if os.path.isfile(os.path.join(ORIG, f)): shutil.copy(os.path.join(ORIG, f), work)
    src = open(os.path.join(work, '2048.c'), encoding='latin-1').read()
    chr_ = bytearray(open(os.path.join(work, '2048.chr'), 'rb').read())

    # はじめの 画面の 名前表
    m = re.search(r'(BKG0\[1024\] = \{)(.*?)(\};)', src, re.S)
    bkg0 = [int(x, 16) for x in re.findall(r'0x[0-9a-fA-F]+', m.group(2))]
    m1 = re.search(r'BKG1\[1024\] = \{(.*?)\};', src, re.S)
    bkg1 = [int(x, 16) for x in re.findall(r'0x[0-9a-fA-F]+', m1.group(1))]
    asc = lambda t: [0 if ch == ' ' else ord(ch) - 0x20 for ch in t]   # 元の 英字の タイル (ASCII - 0x20)
    if EN:
        # 英語版: 元の 文の 行 17・19 を 20・21 に 下げ、モードの 説明と「UNOFFICIAL MOD」を 足す (行 1 は 盤の 上の「MOVES」)
        r17, r19 = bkg0[17 * 32:18 * 32], bkg0[19 * 32:20 * 32]
        for r in (17, 19): bkg0[r * 32:r * 32 + 32] = [0] * 32
        bkg0[20 * 32:21 * 32], bkg0[21 * 32:22 * 32] = r17, r19
        for r, c, t in ((15, 14, '2048 IN A LINE'), (18, 14, 'MAKE A 2048 TILE'), (23, 9, 'UNOFFICIAL MOD')):
            bkg0[r * 32 + c:r * 32 + c + len(t)] = asc(t)
        bkg1[1 * 32 + 3:1 * 32 + 8] = asc('MOVES')
    else:
        for r in CLEAR_ROWS: bkg0[r * 32:r * 32 + 32] = [0] * 32
        for r in (15, 18): bkg0[r * 32 + 14:r * 32 + 16] = [0x12, 0x10]   # モードの 説明の「20」(背景の 数字。残りは スプライト)
    # 盤の 外 (16x16 の ブロックの 列 0・14・15、行 0・14) は パレット 0 に する: 外から 入る 新しい カードに 色が つく。
    # そこは 何も 描いて いない ので 見た目は 変わらない
    for by in range(15):
        for bx in range(16):
            if bx in (0, 14, 15) or by in (0, 14):
                i, sh = 960 + (by >> 1) * 8 + (bx >> 1), ((by & 1) << 2) | ((bx & 1) << 1)
                bkg1[i] &= ~(3 << sh) & 255
    body1 = ',\n    '.join(','.join('0x%02x' % x for x in bkg1[i:i + 32]) for i in range(0, 1024, 32))
    src = src[:m1.start(1)] + '\n    ' + body1 + '\n' + src[m1.end(1):]
    m = re.search(r'(BKG0\[1024\] = \{)(.*?)(\};)', src, re.S)

    # 背景が 使う タイル (文の 行を 消した あと) と、ます目の 数字の タイル
    used = set(bkg0[:960]) | set(bkg1[:960])
    for val in range(12):
        sp = (val << 2) + (0xA0 if val > 7 else 0x70 if val > 3 else 0x40)
        for r in range(4):
            for c in range(4): used.add((sp + r * 16 + c) & 255)
    free = [t for t in range(1, 0xE0) if t not in used]      # show_msg は 字 - 0x20 なので $DF まで
    chars = [] if EN else sorted(set(''.join(t for _, t in TITLE) + ''.join(MSG.values()) + 'リーチ｜') - {' ', '1'})   # リーチ: 列の ラベル
    assert len(chars) <= len(free), f'かなが {len(chars)} 字、空きは {len(free)}'
    tile = {' ': 0, '1': 0x11}
    chr_[0x1000:0x2000] = chr_[0:0x1000]                     # 後ろ半分 = 前半の 写し (背景用)
    # 動く カードの 矢印 (スプライト、前半の CHR の $F8・$F9)。背景は 上で 写した 後ろ半分を 使うので、前半を 見るのは スプライトだけ (NEW の $1A・$1B と 空の $00)。色 2 = 白
    RIGHT = [0x08, 0x0C, 0xFE, 0xFF, 0xFE, 0x0C, 0x08, 0x00]
    UP = [0x18, 0x3C, 0x7E, 0xFF, 0x3C, 0x3C, 0x3C, 0x00]
    # 手数の 字 (スプライト): かなは 前半の $E0〜 (前半を 見るのは スプライトだけ)。数字は 元の 字 ($10〜$19) を そのまま
    SPRK = {'て': 'K_TE', 'す': 'K_SU', 'う': 'K_U', 'そ': 'K_SO', 'ろ': 'K_RO', 'え': 'K_E', 'ば': 'K_BA', 'で': 'K_DE', 'き': 'K_KI', 'る': 'K_RU', 'ま': 'K_MA'}
    kdefs = ''
    for i, (ch, name) in enumerate(SPRK.items()):
        t = 0xE0 + i
        chr_[t * 16:t * 16 + 16] = bytes(8) + bytes(FONT[ch])
        kdefs += '#define %s 0x%02x\n' % (name, t)
    for t, g in ((0xF8, RIGHT), (0xF9, UP)):
        assert t not in (0, 0x1A, 0x1B)               # 背景は 後ろ半分の 写しを 使うので、前半は スプライト だけ
        chr_[t * 16:t * 16 + 16] = bytes(8) + bytes(g)
    for ch, t in zip(chars, free):
        g = FONT[ch]; tile[ch] = t
        chr_[0x1000 + t * 16:0x1000 + t * 16 + 16] = bytes(8) + bytes(g)   # 色 2 (元の 英字と 同じ 赤)

    for r, text in ([] if EN else TITLE):
        c0 = (32 - len(text)) // 2
        for i, ch in enumerate(text): bkg0[r * 32 + c0 + i] = tile[ch]
    body = ',\n    '.join(','.join('0x%02x' % x for x in bkg0[i:i + 32]) for i in range(0, 1024, 32))
    src = src[:m.start(2)] + '\n    ' + body + '\n' + src[m.end(2):]

    for en, ja in ([] if EN else MSG.items()):
        assert src.count('"' + en + '"') == 1 and len(ja) <= 21
        src = src.replace('"' + en + '"', '"' + ''.join('\\x%02x' % (tile[ch] + 0x20) for ch in ja) + '"')

    # 元の check_state() は、空いた マスが あると 2048 を さがす 前に NO_CHANGE で 終わる (盤が うまるまで クリアに ならない)。
    # 2048 を さがす ところを 前に 出して、できたら すぐ クリアに する (持ち主の 指示 2026-12-11)
    o = ('    if(count_empty() != 0) return NO_CHANGE;\n'
         '    for(i=0; i<MAP_H; i++)\n'
         '        for(j=0; j<MAP_W; j++)\n'
         '            if(MAP_VAL(map[i][j]) == 11) return GAME_WON; // "2048"\n')
    assert src.count(o) == 1
    src = src.replace(o, '    for(i=0; i<MAP_H; i++)\n'
                         '        for(j=0; j<MAP_W; j++)\n'
                         '            if(MAP_VAL(map[i][j]) == 11) return GAME_WON; // "2048"\n'
                         '    if(count_empty() != 0) return NO_CHANGE;\n')
    # 背景の パレット 3 (元は 使って いない) を 白に: 合わさる ときに カードが 光る 色
    o = '0x0E,0x1D,0x2D,0x3D,0x0E,COL_1,COL_2,COL_3,0x0E,COL_1,COL_2,COL_3,'
    assert src.count(o) == 1
    src = src.replace(o, '0x0E,0x1D,0x2D,0x3D,0x0E,0x28,COL_2,COL_3,0x0E,0x30,0x30,0x30,')   # パレット 2 の 色 1 = リーチの 枠 (黄)
    # 背景は 後ろ半分の CHR
    o = 'pal_all(PALETTE);'
    assert src.count(o) == 1
    src = src.replace(o, o + '\n    bank_bg(1); // 8BIT-HUB: background uses the 2nd half (with kana)')

    # リーチの ラベルの 字の タイル番号
    if EN:
        defs = ('#define LANG_EN 1\n#define REACH_N 5\n'
                'static const unsigned char REACH_V[5] = {%s}, REACH_H[5] = {%s};\n' % ((','.join('0x%02x' % t for t in asc('REACH')),) * 2))
    else:
        defs = ('#define REACH_N 3\n'
                'static const unsigned char REACH_V[3] = {0x%02x,0x%02x,0x%02x}, REACH_H[3] = {0x%02x,0x%02x,0x%02x};\n'
                % (tile['リ'], tile['｜'], tile['チ'], tile['リ'], tile['ー'], tile['チ']))
    # 途中の 動き
    mark = '// shows single frame of notification'
    assert src.count(mark) == 1
    src = src.replace(mark, defs + kdefs + ANIM + '\n' + mark)
    for d in ('LEFT', 'RIGHT', 'UP', 'DOWN'):
        o = 'has_changed = move(PAD_%s);' % d
        assert src.count(o) == 1
        src = src.replace(o, 'has_changed = move_anim(PAD_%s);' % d)
    o = '            show_point_notification();\n'
    assert src.count(o) == 1
    src = src.replace(o, o + '            pal_col(9, (frame_cnt1 & 16) ? 0x30 : 0x28); // 8BIT-HUB: reach frame blinks\n')
    src = src.replace('int main() {', 'extern unsigned char frame_cnt1;\n#pragma zpsym("frame_cnt1")\nint main() {', 1)
    crt = open(os.path.join(work, 'crt0.s'), encoding='latin-1').read()
    o2 = 'FRAME_CNT1: \t\t.res 1'
    assert crt.count(o2) == 1
    open(os.path.join(work, 'crt0.s'), 'w', encoding='latin-1').write(crt.replace(o2, o2 + '\n.exportzp _frame_cnt1 := FRAME_CNT1'))
    # かくした NEW の スプライトは 画面の 外 (y 240) に (元は 左上 0,0 に 32 枚 かさなり、上の 手数の 字が 消える)
    o = 'oam_buff = oam_spr(0, 0, 0, 0, oam_buff);'
    assert src.count(o) == 2
    src = src.replace(o, 'oam_buff = oam_spr(0, 240, 0, 0, oam_buff);')
    # EASY: 列の「2048」でも クリア
    o = 'unsigned char __fastcall__ check_state(void) {\n    static unsigned char i, j;\n'
    assert src.count(o) == 1
    src = src.replace(o, o + '    if(line_clear) return GAME_WON; // 8BIT-HUB EASY: "2048" in a line\n')
    # タイトルで モードを えらぶ (上下・左右)
    o = 'while(!(pad_poll(0) & PAD_START)) { rseed++; }'
    assert src.count(o) == 1
    src = src.replace(o, 'while(!(pad_poll(0) & PAD_START)) { rseed++; title_mode(); }')
    # クリアした 2048 の タイルを スタートまで 光らせる
    w = 'while(!(pad_poll(0) & PAD_START));'
    k = src.index(w, src.index('case GAME_WON:'))
    src = src[:k] + 'win_glow();' + src[k + len(w):]
    o = 'if(has_changed) add_cell();'
    assert src.count(o) == 1
    src = src.replace(o, 'if(has_changed) { add_cell(); enter_anim(); if(nmoves < 9999) nmoves++; draw_score(); check_lines(1); }')
    o = 'show_msg("                     ");'
    assert src.count(o) == 1
    src = src.replace(o, o + ' lfull_prev = 0; check_lines(0); nmoves = 0; line_clear = 0; draw_score();')
    o = 'music_on = music_on ? 0 : 1;'
    assert src.count(o) == 1
    src = src.replace(o, o + ' g_mus = music_on;')

    open(os.path.join(work, '2048.c'), 'w', encoding='latin-1').write(src)
    open(os.path.join(work, '2048.chr'), 'wb').write(chr_)
    # 効果音 (FamiTone2 の 効果音を 使う。元は 切って ある): 動かした とき (上・下・左・右) と 合わさった とき
    crt = open(os.path.join(work, 'crt0.s'), encoding='latin-1').read()
    for a, b in (('FT_SFX_STREAMS\t\t\t= 4', 'FT_SFX_STREAMS\t\t\t= 2'), ('.define FT_SFX_ENABLE   0', '.define FT_SFX_ENABLE   1')):
        assert crt.count(a) == 1, a
        crt = crt.replace(a, b)
    open(os.path.join(work, 'crt0.s'), 'w', encoding='latin-1').write(crt)
    def pul(ch, frames, duty=2):
        # frames: (period, volume) を 1 コマずつ。最後に 音を 止める
        out, base = [], 3 * ch
        for t, v in frames:
            out += [0x80 + base, (duty << 6) | 0x30 | v, 0x81 + base, t & 255, 0x82 + base, t >> 8, 1]
        return out + [0x80 + base, 0x30, 0]
    SFX = [
        pul(1, [(0x1A0, 13), (0x160, 12), (0x120, 9), (0x0F0, 5)], 1),   # 上: 上がる
        pul(1, [(0x0F0, 13), (0x120, 12), (0x160, 9), (0x1A0, 5)], 1),   # 下: 下がる
        pul(1, [(0x150, 13), (0x150, 11), (0x170, 8), (0x170, 4)], 0),   # 左: 低め
        pul(1, [(0x0E0, 13), (0x0E0, 11), (0x0D0, 8), (0x0D0, 4)], 0),   # 右: 高め
    ]
    for lo, hi in ((0x0D5, 0x08E), (0x0A9, 0x071), (0x07F, 0x054)):  # 合わさる: キン (2 音)。数が 大きいほど 高い
        SFX.append(pul(0, [(lo, 15), (lo, 14), (hi, 15), (hi, 13), (hi, 10), (hi, 7), (hi, 4), (hi, 2)]))
    # 列の「2048」の 曲: ド ミ ソ ド (8 コマずつ)
    SFX.append(pul(0, [(t, v) for t in (106, 84, 70, 52) for v in (15, 15, 14, 14, 13, 13, 12, 12)], 2))
    snd = 'sounds:\n\t.word @ntsc\n\t.word @ntsc\n@ntsc:\n'
    snd += ''.join('\t.word @sfx%d\n' % i for i in range(len(SFX)))
    snd += ''.join('@sfx%d:\n\t.byte %s\n' % (i, ','.join('$%02x' % b for b in d)) for i, d in enumerate(SFX))
    open(os.path.join(work, 'sounds.s'), 'w').write(snd)
    # 足した 動きで 16K に 入らないので 32K (NROM-256) に する。DPCM の 置き場 ($C000〜) は そのまま
    cfg = open(os.path.join(work, '2048.cfg')).read()
    assert cfg.count('start = $c000, size = $3fc0') == 1
    open(os.path.join(work, '2048.cfg'), 'w').write(cfg.replace('start = $c000, size = $3fc0', 'start = $8000, size = $7fc0'))
    crt = open(os.path.join(work, 'crt0.s'), encoding='latin-1').read()
    assert crt.count('NES_PRG_BANKS = 1') == 1
    open(os.path.join(work, 'crt0.s'), 'w', encoding='latin-1').write(crt.replace('NES_PRG_BANKS = 1', 'NES_PRG_BANKS = 2'))
    b = lambda *a: subprocess.run(a, cwd=work, check=True)
    b(CC65 + '/bin/cc65', '-Oi', '--add-source', '-t', 'nes', '2048.c', '-o', '2048.s')
    b(CC65 + '/bin/ca65', 'crt0.s', '-o', 'crt0.o')
    if os.environ.get('DUMP'): shutil.copy(os.path.join(work, '2048.s'), os.environ['DUMP'])
    b(CC65 + '/bin/ca65', '2048.s', '-o', '2048.o')
    b(CC65 + '/bin/ld65', '-C', '2048.cfg', '-o', OUT, 'crt0.o', '2048.o', CC65 + '/lib/nes.lib')
    print(OUT, os.path.getsize(OUT), 'bytes,', 'English' if EN else '%d かな' % len(chars))
finally:
    shutil.rmtree(work, ignore_errors=True)
