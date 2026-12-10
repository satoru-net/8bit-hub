# 2048 (mmuszkow、Unlicense) の 日本語版 (非公式) を、作者の C の ソースから 作る。
# 作者 (Maciek さん) からは 2026-12-10 に メールで 翻訳の 許可を もらった。
# usage: python3 2048_ja.py [out.nes]   (cc65 が 要る。場所は 環境変数 CC65 か /root/basicmag/re8/tools/cc65)
#
# しくみ
#  - ../original/ の ソースを 一時 フォルダに 写して、2048.c と 2048.chr を 書きかえて から cc65 で 作る
#  - 文: はじめの 画面 (BKG0) の 英語 4 行を かなに し、「ひこうしき にほんごばん」を 足す。
#    右の はしに たてに 出る 文 (show_msg) も かなに する。たて書きの「ー」は たての 棒の 字を 使う
#  - かなの 字形 (美咲フォント 8x8、kana8.json) の 置き場: 元は 背景と スプライトが 同じ 前半の CHR を 使う。
#    後ろ半分 (空っぽ) に 前半を 写して 背景だけ そちらを 使い (bank_bg(1))、使わなく なった 英字と 空きの タイルに かなを 置く
#  - 足した 動き: 方向キーを 押すと、タイルが 1 マスずつ すべって から 合わさる (途中が 見える)。
#    どこに 動くか・何が 合わさるかは 元の move() の まま (ルールは 変えない)。コードが ふえて 16K に 入らないので 32K (NROM-256) に する
import sys, os, re, json, shutil, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(HERE, '..', 'original')
OUT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '2048_ja.nes'))
CC65 = os.environ.get('CC65', '/root/basicmag/re8/tools/cc65')
FONT = json.load(open(os.path.join(HERE, 'kana8.json'), encoding='utf-8'))
FONT['｜'] = [0, 16, 16, 16, 16, 16, 16, 0]          # たて書きの「ー」

# はじめの 画面: (行, 文)。行 2・12・17・19 の 英語は 消す
TITLE = [(2, 'この タイルを'), (12, 'つくろう!'), (17, 'スタートで はじめる'), (19, 'セレクトで おとを とめる'), (23, 'ひこうしき にほんごばん')]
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

void __fastcall__ buf_cell(unsigned char y, unsigned char x, unsigned char val) {
    static unsigned char k, sprite;
    sprite = val<<2;
    if(val > 7) sprite += 0xA0;
    else if(val > 3) sprite += 0x70;
    else sprite += 0x40;
    addr = NTADR_C(4+x*6, 4+y*6);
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

// shows the tiles sliding before move() changes the map. Returns 1 if something was drawn
unsigned char __fastcall__ animate(unsigned char dir) {
    static unsigned char l, k, v, d, merged, n, a, an, s, maxd, pos;
    static unsigned char asrc[16], adst[16], aval[16], aline[16];
    an = 0; maxd = 0;
    for(l=0; l<4; l++) {
        n = 0; d = 0; merged = 0;
        for(k=0; k<4; k++) {
            v = MAP_VAL(map[CY(dir,l,k)][CX(dir,l,k)]);
            if(v) {
                asrc[an] = k; aval[an] = v; aline[an] = l;
                if(!merged && n > 0 && aval[an-1] == v) { adst[an] = adst[an-1]; merged = 1; }
                else adst[an] = d++;
                if(k - adst[an] > maxd) maxd = k - adst[an];
                n++; an++;
            }
        }
    }
    if(maxd == 0) return 0;
    for(l=0; l<MAP_H; l++)
        for(k=0; k<MAP_W; k++)
            scr[l][k] = MAP_VAL(map[l][k]);
    for(s=1; s<=maxd; s++) {
        memfill(disp, 0, MAP_SIZE);
        for(a=0; a<an; a++) {
            pos = (asrc[a] >= adst[a] + s) ? asrc[a] - s : adst[a];
            disp[CY(dir,aline[a],pos)][CX(dir,aline[a],pos)] = aval[a];
        }
        draw_disp();
        ppu_wait_nmi();   // keep each step on the screen a little
        ppu_wait_nmi();
        ppu_wait_nmi();
    }
    return 1;
}

// slide, then the real move. The screen now shows disp, so the main loop redraws from there
unsigned char __fastcall__ move_anim(unsigned char dir) {
    static unsigned char shown, ret;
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
    for r in CLEAR_ROWS: bkg0[r * 32:r * 32 + 32] = [0] * 32

    # 背景が 使う タイル (文の 行を 消した あと) と、ます目の 数字の タイル
    used = set(bkg0[:960]) | set(bkg1[:960])
    for val in range(12):
        sp = (val << 2) + (0xA0 if val > 7 else 0x70 if val > 3 else 0x40)
        for r in range(4):
            for c in range(4): used.add((sp + r * 16 + c) & 255)
    free = [t for t in range(1, 0xE0) if t not in used]      # show_msg は 字 - 0x20 なので $DF まで
    chars = sorted(set(''.join(t for _, t in TITLE) + ''.join(MSG.values())) - {' ', '1'})
    assert len(chars) <= len(free), f'かなが {len(chars)} 字、空きは {len(free)}'
    tile = {' ': 0, '1': 0x11}
    chr_[0x1000:0x2000] = chr_[0:0x1000]                     # 後ろ半分 = 前半の 写し (背景用)
    for ch, t in zip(chars, free):
        g = FONT[ch]; tile[ch] = t
        chr_[0x1000 + t * 16:0x1000 + t * 16 + 16] = bytes(8) + bytes(g)   # 色 2 (元の 英字と 同じ 赤)

    for r, text in TITLE:
        c0 = (32 - len(text)) // 2
        for i, ch in enumerate(text): bkg0[r * 32 + c0 + i] = tile[ch]
    body = ',\n    '.join(','.join('0x%02x' % x for x in bkg0[i:i + 32]) for i in range(0, 1024, 32))
    src = src[:m.start(2)] + '\n    ' + body + '\n' + src[m.end(2):]

    for en, ja in MSG.items():
        assert src.count('"' + en + '"') == 1 and len(ja) <= 21
        src = src.replace('"' + en + '"', '"' + ''.join('\\x%02x' % (tile[ch] + 0x20) for ch in ja) + '"')

    # 背景は 後ろ半分の CHR
    o = 'pal_all(PALETTE);'
    assert src.count(o) == 1
    src = src.replace(o, o + '\n    bank_bg(1); // 8BIT-HUB: background uses the 2nd half (with kana)')

    # 途中の 動き
    mark = '// shows single frame of notification'
    assert src.count(mark) == 1
    src = src.replace(mark, ANIM + '\n' + mark)
    for d in ('LEFT', 'RIGHT', 'UP', 'DOWN'):
        o = 'has_changed = move(PAD_%s);' % d
        assert src.count(o) == 1
        src = src.replace(o, 'has_changed = move_anim(PAD_%s);' % d)

    open(os.path.join(work, '2048.c'), 'w', encoding='latin-1').write(src)
    open(os.path.join(work, '2048.chr'), 'wb').write(chr_)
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
    b(CC65 + '/bin/ca65', '2048.s', '-o', '2048.o')
    b(CC65 + '/bin/ld65', '-C', '2048.cfg', '-o', OUT, 'crt0.o', '2048.o', CC65 + '/lib/nes.lib')
    print(OUT, os.path.getsize(OUT), 'bytes,', len(chars), 'かな')
finally:
    shutil.rmtree(work, ignore_errors=True)
