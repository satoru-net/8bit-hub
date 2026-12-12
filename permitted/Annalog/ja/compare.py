#!/usr/bin/env python3
# Annalog 日本語版 (非公式) の 英語と 日本語の 対照表 (compare.html) を 作る。
# 作者の Matthew Steele さんが 訳を 確かめやすい ように、英語の ページに する。
# 中身: 名前と ことば (GLOSSARY.md)・場所の 名前・アップグレード・題名と メニュー・会話 (495)・英語の まま 残した 文。
# 読み方の ローマ字は この スクリプトが かなから 機械的に 作る。
# usage: python3 ja/compare.py [out.html]
import glob, os, re, sys, html, unicodedata
sys.dont_write_bytecode = True   # build/ に __pycache__ を 作らない (公開 フォルダが よごれる)
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'compare.html')
SRC_EN = os.path.join(TOP, 'original')
SRC_JA = os.path.join(HERE, 'source')
sys.path.insert(0, os.path.join(SRC_JA, 'build'))
from kana import BANK_KANA, LOW_KANA

# ---- かなの タイル番号 → 文字 ----
setup = open(os.path.join(SRC_JA, 'build', 'ja_setup.py'), encoding='utf-8').read()
TITLE_OBJ = re.search(r"TITLE_OBJ = '([^']*)'", setup).group(1)
TITLE_BG = re.search(r"TITLE_BG = '([^']*)'", setup).group(1)
PAUSE_KANA = re.search(r"PAUSE_KANA = '([^']*)'", setup).group(1)

def tile(b, ctx):
    if ctx == 'title-obj': return TITLE_OBJ[b]
    if ctx == 'pause' and 0x01 <= b <= 0x1d: return PAUSE_KANA[b - 1]
    if 0x1e <= b <= 0x39: return LOW_KANA[b - 0x1e]
    if ctx == 'title-bg' and 0xb0 <= b < 0xb0 + len(TITLE_BG): return TITLE_BG[b - 0xb0]
    if 0x80 <= b <= 0xbf: return BANK_KANA[b - 0x80]
    raise ValueError(hex(b))

def compose(s):
    # ゲームでは だく点 (゛゜) が 1 文字。読む ための 表では 前の 字と 合わせる
    s = s.replace('゛', '゙').replace('゜', '゚')
    return unicodedata.normalize('NFC', s).replace('゙', '゛').replace('゚', '゜')

def decode(args, ctx):
    out = ''
    for a in re.findall(r'"[^"]*"|\$[0-9a-fA-F]{2}', args):
        out += a[1:-1] if a.startswith('"') else tile(int(a[1:], 16), ctx)
    return re.sub(r'(?<=[ァ-ヶ゛゜])-', 'ー', compose(out))

# ---- ローマ字 (ヘボン式に 近い 形。読む 手がかり だけ) ----
R = {}
for row_ in ('あいうえお a i u e o', 'かきくけこ ka ki ku ke ko', 'さしすせそ sa shi su se so', 'たちつてと ta chi tsu te to',
             'なにぬねの na ni nu ne no', 'はひふへほ ha hi fu he ho', 'まみむめも ma mi mu me mo', 'やゆよ ya yu yo',
             'らりるれろ ra ri ru re ro', 'わをん wa o n', 'がぎぐげご ga gi gu ge go', 'ざじずぜぞ za ji zu ze zo',
             'だぢづでど da ji zu de do', 'ばびぶべぼ ba bi bu be bo', 'ぱぴぷぺぽ pa pi pu pe po', 'ぁぃぅぇぉ a i u e o'):
    k, *r = row_.split()
    for c, x in zip(k, r): R[c] = x
YOON = {'ゃ': 'a', 'ゅ': 'u', 'ょ': 'o'}
PART = {'': ' wa', '': ' e', '': ' o'}   # 助詞は 前を あけて 読みやすく
def romaji(s):
    s = re.sub(r'(?<=[ぁ-んァ-ヶー゛])は(?=[ .,!?\n]|$)', '', s)
    s = re.sub(r'(?<=[ぁ-んァ-ヶー゛])へ(?=[ .,!?\n]|$)', '', s)
    s = re.sub(r'(?<=[ぁ-んァ-ヶー゛])を', '', s)
    s = ''.join(chr(ord(c) - 0x60) if 'ァ' <= c <= 'ヶ' else c for c in s).replace('ヴ', 'ゔ')
    s = s.replace('゛', '').replace('゜', '')   # 合わせられ なかった だく点
    out, i, sokuon = [], 0, False
    while i < len(s):
        c = s[i]
        if c == 'っ': sokuon = True; i += 1; continue
        if c in PART: syl = PART[c]
        elif c == 'ゔ': syl = 'vu'
        elif c in R:
            syl = R[c]
            if i + 1 < len(s) and s[i + 1] in YOON and syl.endswith('i') and len(syl) > 1:
                base = syl[:-1]; v = YOON[s[i + 1]]
                syl = {'sh': 'sh' + v, 'ch': 'ch' + v, 'j': 'j' + v}.get(base, base + 'y' + v); i += 1
            elif i + 1 < len(s) and s[i + 1] in 'ぁぃぅぇぉ' and syl[-1] in 'aiueo' and len(syl) > 1:
                syl = syl[:-1] + R[s[i + 1]]; i += 1
        elif c in YOON: syl = 'y' + YOON[c]
        elif c == 'ー' or (c == '-' and out and out[-1][-1:] in 'aiueo'):
            syl = out[-1][-1] if out and out[-1][-1:] in 'aiueo' else '-'
        else:
            syl = c
        if sokuon and syl[:1].isalpha() and syl[0] not in 'aiueo':
            syl = ('t' if syl.startswith('ch') else syl[0]) + syl
        sokuon = False
        if out and out[-1] == 'n' and syl[:1] in ('a', 'i', 'u', 'e', 'o', 'y'): out[-1] = "n'"
        out.append(syl); i += 1
    return ''.join(out)

# ---- 会話 (text*.txt) ----
def entries(path):
    d, name, lines = {}, None, []
    for raw in open(path, encoding='utf-8'):
        line = raw.rstrip('\n')
        if line.startswith('@'):
            name, lines = line[1:].strip(), []; d[name] = lines
        elif name is not None:
            if line.strip() == '' and lines and lines[-1][-1:] in '#%': continue
            lines.append(line)
    return d
SYM = {'kTileIdBgArrowDown': '↓', 'kTileIdBgArrowUp': '↑', 'kTileIdBgArrowLeft': '←', 'kTileIdBgArrowRight': '→',
       'kTileIdBgCmpNe': '≠', 'kTileIdBgCmpGe': '≥', 'kTileIdBgCmpLe': '≤'}
def show_lines(lines):
    lines = list(lines)
    while lines and not lines[-1].strip(): lines.pop()
    q = bool(lines) and lines[-1].endswith('%')
    if lines: lines[-1] = lines[-1][:-1] if lines[-1][-1:] in '#%' else lines[-1]
    t = '\n'.join(lines)
    t = re.sub(r'\{(\w+)\}', lambda m: SYM.get(m.group(1), '{' + m.group(1) + '}'), t)
    t = re.sub(r'\[[0-9a-fA-F]{4}\]', '▪', t)
    return t, q

EN, JA, ORDER = {}, {}, []
for f in ('text0.txt', 'text1.txt', 'text2.txt'):
    e = entries(os.path.join(SRC_EN, 'src', 'text', f)); j = entries(os.path.join(SRC_JA, 'ja', f))
    assert set(e) == set(j), f
    EN.update(e); JA.update(j); ORDER += list(e)
assert len(ORDER) == 495, len(ORDER)

def esc(s): return html.escape(s, quote=True)
def pre(s): return '<div class="t">' + esc(s) + '</div>'
def row(cells, cls=''):
    return '<tr' + (f' class="{cls}"' if cls else '') + '>' + ''.join(f'<td class="{c}">{v}</td>' for c, v in cells) + '</tr>'
def ja_cell(s): return pre(s)
def ro_cell(s): return '<div class="t r">' + esc(romaji(s)) + '</div>'

sections = []   # (id, title, intro, head, rows)

# 1. 名前と ことば (GLOSSARY.md)
gl = []
for line in open(os.path.join(SRC_JA, 'ja', 'GLOSSARY.md'), encoding='utf-8'):
    line = line.strip()
    if not line.startswith('- '): continue
    line = line[len('- 名前:'):] if line.startswith('- 名前:') else line[2:]
    for part in line.split(' / '):
        part = part.strip().rstrip('/').strip()
        m = re.match(r"^([A-Za-z][A-Za-z .'\-]*?)\s+([ぁ-ヶー].*)$", part)
        if m: gl.append((m.group(1).strip(), m.group(2).strip()))
seen, glr = set(), []
for en, ja in gl:
    if (en.lower(), ja) in seen: continue
    seen.add((en.lower(), ja)); glr.append((en, ja))
sections.append(('names', 'Names and terms', 'How names and recurring words are translated (from the translation glossary, ja/GLOSSARY.md).',
                 ('English', 'Japanese'), [row([('en', esc(en)), ('ja', ja_cell(ja))]) for en, ja in glr]))

# 2. 場所の 名前 (ソースの 中の 訳)
def src_rows(fname, ctx):
    rows = []
    for line in open(os.path.join(SRC_JA, 'src', fname), encoding='utf-8'):
        if '(Japanese version)' not in line: continue
        code, _, comment = line.partition(';')
        m = re.search(r'\(Japanese version\)\s*"?([^"]+?)"?\s*$', comment)
        if not m or ('.byte' not in code and 'd_xfer_data' not in code): continue
        args = code.split('.byte', 1)[1] if '.byte' in code else code.split('d_xfer_data', 1)[1]
        rows.append((m.group(1).strip(), decode(args, ctx).strip()))
    return rows
areas = src_rows('area.asm', 'pause')
sections.append(('places', 'Area names', 'Shown on the pause screen map.', ('English', 'Japanese'),
                 [row([('en', esc(en.title())), ('ja', ja_cell(ja))]) for en, ja in areas]))

# 3. アップグレード (アイテム)
ups = [n for n in ORDER if n.startswith('Upgrade')]
def dlg_rows(names):
    out = []
    for n in names:
        en, q = show_lines(EN[n]); ja, _ = show_lines(JA[n])
        yn = '<span class="yn">Yes / No</span>' if q else ''
        out.append(row([('id', esc(n)), ('en', pre(en) + yn), ('ja', ja_cell(ja) + yn)]))
    return out
sections.append(('upgrades', 'Upgrades (items)', 'The text shown when Anna collects an upgrade.', ('ID', 'English', 'Japanese'), dlg_rows(ups)))

# 4. 題名・メニュー・画面
menu = []
ti = open(os.path.join(SRC_JA, 'src', 'title.asm'), encoding='utf-8').read()
for m in re.finditer(r'\.byte ([^;\n]+);\s*\(Japanese version\) (\w[\w ]*)', ti):
    if m.group(1).startswith('$b7'): continue   # けす 確認の 文 (BG、下で あつかう)
    menu.append(('Title menu', m.group(2).strip(), decode(m.group(1), 'title-obj')))
m = re.search(r'\.byte (\$b7[^;\n]*)', ti)
menu.append(('Title menu', 'DELETE EXISTING SAVE DATA?', decode(m.group(1), 'title-bg')))
pro = open(os.path.join(SRC_JA, 'src', 'prologue.asm'), encoding='utf-8').read()
pro_en = re.findall(r'd_xfer_text_row \d+, "([^"]+)"', pro)
pro_ja = [decode(a, 'window') for a in re.findall(r'^\s*\.byte (\$[^\n]+)$', pro, re.M)]
for en, ja in zip(pro_en, pro_ja): menu.append(('Prologue (English is also shown)', en.capitalize(), ja))
for en, ja in src_rows('pause.asm', 'pause'): menu.append(('Pause screen', en.strip().rstrip(':').capitalize(), ja.rstrip(': ').strip()))
for en, ja in src_rows('paper.asm', 'pause'): menu.append(('Pause screen', en.strip().rstrip(':'), ja.split(':')[0]))
for en, ja in src_rows('console.asm', 'window'): menu.append(('Program console', en.strip(), ja))
for en, ja in src_rows('menus/opcode.asm', 'window'): menu.append(('Instruction menu', en.strip(), ja))
for en, ja in src_rows('menus/erase.asm', 'window'): menu.append(('Erase program menu', en.strip(), ja))
for en, ja in src_rows('menus/debug.asm', 'window'): menu.append(('Debug menu', en.strip(), ja))
menu.append(('Pause screen', 'Time', 'タイム'))
# 設定の 画面: 日本語と 英語の 文が 同じ 順に ならんで いる (src/settings.asm)
se = open(os.path.join(SRC_JA, 'src', 'settings.asm'), encoding='utf-8').read()
def set_block(name): return re.findall(r'^    \.byte ("[^;\n]*|\$[^;\n]*)(?:; "([^"]*)")?$', se.split(f'.PROC {name}\n')[1].split('.ENDPROC')[0], re.M)
sj = [c.strip() for _, c in set_block('DataC_Title_SettingsTextJa_sXfer_arr')]; sn = [a.strip().strip('"').strip() for a, _ in set_block('DataC_Title_SettingsTextEn_sXfer_arr')]
assert len(sj) == len(sn) == 7, (sj, sn)
set_text = []
for en, ja in zip(sn, sj):
    for x in zip(re.split(r' {2,}', en), re.split(r' {2,}', ja)):
        if x not in set_text: set_text.append(x)
menu += [('Settings screen (new)', en, ja) for en, ja in set_text]
menu.sort(key=lambda m, o=list(dict.fromkeys(g for g, *_ in menu)): o.index(m[0]))
mrows, last = [], None
for grp, en, ja in menu:
    if grp != last: mrows.append(f'<tr class="g"><th colspan="2">{esc(grp)}</th></tr>'); last = grp
    mrows.append(row([('en', pre(en)), ('ja', ja_cell(ja))]))
sections.append(('menus', 'Title, menus and screens', 'Text that is written in the assembly source instead of the text files.',
                 ('English', 'Japanese'), mrows))

# 5. 会話 (場所ごと)
AREA = [('Town', 'Bartik Town'), ('Prison', 'Prison Caves'), ('Mermaid', 'Mermaid Vale'), ('Garden', 'Vine Garden'), ('Temple', 'Lost Temple'),
        ('Crypt', 'Hidden Crypt'), ('City', 'Ancient City'), ('Factory', 'Rust Factory'), ('Lava', 'Volcanic Pit'), ('Mine', 'Salt Mines'),
        ('Sewer', 'Old Waterway'), ('Shadow', 'Shadow Labs'), ('Core', 'Power Core'), ('Paper', 'Papers (notes found around the world)')]
used = set(ups)
for pre_, title in AREA:
    names = [n for n in ORDER if n.startswith(pre_) and n not in used]
    used.update(names)
    if names: sections.append(('d-' + pre_.lower(), title, f'{len(names)} messages.', ('ID', 'English', 'Japanese'), dlg_rows(names)))
rest = [n for n in ORDER if n not in used]
if rest: sections.append(('d-other', 'Other messages', f'{len(rest)} messages.', ('ID', 'English', 'Japanese'), dlg_rows(rest)))

# 6. 英語の まま (大文字に した) もの
kept = []
for fname in ('credits.asm', 'epilogue.asm', 'finale.asm', 'fake.asm'):
    a = open(os.path.join(SRC_EN, 'src', fname), encoding='utf-8').read().split('\n')
    b = open(os.path.join(SRC_JA, 'src', fname), encoding='utf-8').read().split('\n')
    if len(a) != len(b):
        if fname != 'fake.asm': continue
        # 設定で 3 とおり ある: 「日本語 + 元の 命令名」の 表の 行と、元の 行を くらべる
        jx = '\n'.join(b).split('.PROC DataA_Console_FakeMessageJx')[1].split('.ENDPROC')[0].split('\n')
        txt = lambda l: ' '.join(re.findall(r'"([^"]*)"', l)).strip()
        up = {txt(l) for l in jx}
        kept += [('Fake', txt(x), txt(x).upper()) for x in a if '.byte' in x and txt(x) != txt(x).upper() and txt(x).upper() in up]
        continue
    for x, y in zip(a, b):
        if x != y:
            sx = ' '.join(re.findall(r'"([^"]*)"', x)).strip(); sy = ' '.join(re.findall(r'"([^"]*)"', y)).strip()
            if sx and sy and sx.upper() == sy: kept.append((fname[:-4].capitalize(), sx, sy))
krows, last = [], None
for grp, en, up in kept:
    if grp != last: krows.append(f'<tr class="g"><th colspan="2">{esc({"Fake": "Corrupted console screens", "Finale": "Ending"}.get(grp, grp))}</th></tr>'); last = grp
    krows.append(row([('en', pre(en)), ('ja', pre(up))]))
sections.append(('kept', 'Kept in English (changed to capitals)', 'Inside text windows the lowercase letter tiles are swapped for katakana, so English text that is shown in a window uses capital letters. '
                 'This is only the corrupted console screens, when "Menu,Talk" is Japanese and "ProgramCode" is English (see Settings): their stray lowercase letters become capitals (for example "MOzE" is now "MOZE"). Everywhere else (credits, ending, prologue) the original lowercase English is kept.',
                 ('Original', 'Japanese version'), krows))

# 7. 文字の 絵 (CHR タイル): 元と 日本語版で ちがう 1K の まとまりを 並べる。ちがう タイルは 赤い 枠
import zlib, struct, base64
def chr_of(path):
    d = open(path, 'rb').read(); prg = d[4] * 16384
    return d[16 + prg:16 + prg + d[5] * 8192]
def png(w, h, px):   # px: [(r,g,b)] * w*h
    raw = b''.join(b'\0' + bytes(c for p_ in px[y * w:(y + 1) * w] for c in p_) for y in range(h))
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 9)) + ch(b'IEND', b'')
PAL = [(0, 0, 0), (96, 96, 96), (255, 255, 255), (170, 170, 170)]
def bank_png(c, b, mark=None):
    W, H = 16 * 9 + 1, 4 * 9 + 1   # タイルの 間に 1 ドットの すきま
    px = [(40, 40, 40)] * (W * H)
    for t in range(64):
        off = b * 1024 + t * 16; tx, ty = (t % 16) * 9 + 1, (t // 16) * 9 + 1
        if mark and mark[t]:
            for i in range(-1, 9):
                for (x, y) in ((tx + i, ty - 1), (tx + i, ty + 8), (tx - 1, ty + i), (tx + 8, ty + i)):
                    if 0 <= x < W and 0 <= y < H: px[y * W + x] = (220, 40, 40)
        for y in range(8):
            lo, hi = c[off + y], c[off + y + 8]
            for x in range(8):
                px[(ty + y) * W + tx + x] = PAL[((lo >> (7 - x)) & 1) | (((hi >> (7 - x)) & 1) << 1)]
    return '<img class="chr" alt="" src="data:image/png;base64,' + base64.b64encode(png(W, H, px)).decode() + '">'
CHR_NOTE = {
    24: 'Was empty. The kana font for text windows (dialog, consoles, papers): all hiragana, dakuten marks, and some katakana. The window IRQ maps it into CHR08 only inside the window.',
    25: 'Was empty. The pause screen: 29 kana used by the area names on the map, plus the same katakana as bank 26.',
    26: 'Was empty. A copy of bank 0 with 28 katakana in place of the lowercase letters (and two free tiles). The window IRQ maps it into CHR00 only inside the window, so bank 0 itself is unchanged and lowercase English still works elsewhere.',
    27: 'Was empty. A copy of the uppercase font (bank 0x40 tiles) with the katakana small yu (ュ) in place of the backtick. Mapped into CHR04 inside the window and on the pause screen.',
    52: 'Free tiles in the title screen bank: the kana for the "erase save data?" question.',
    114: 'Free tiles in a sprite bank: the kana for the title menu (CONTINUE / NEW GAME / SETTINGS / CREDITS, YES / ERASE).',
}
try:
    co = chr_of(os.path.join(TOP, 'original', 'annalog.nes')); cj = chr_of(os.path.join(HERE, 'annalog_ja.nes'))
    trows = []
    for b in range(len(co) // 1024):   # 後ろの 半分 (バンク + 128) は 元の 絵の 写し (設定で 英語に した とき 用)
        if co[b * 1024:(b + 1) * 1024] == cj[b * 1024:(b + 1) * 1024]: continue
        mark = [co[b * 1024 + t * 16:b * 1024 + t * 16 + 16] != cj[b * 1024 + t * 16:b * 1024 + t * 16 + 16] for t in range(64)]
        note = esc(CHR_NOTE.get(b, 'Machine diagram pictures (and other tiles in the same bank): the machine name at the top is redrawn in katakana.')) + f'<br><span class="yn">{sum(mark)} tiles changed</span>'
        trows.append(row([('id', f'CHR bank {b} (1 KB)<br>' + note), ('en', bank_png(co, b)), ('ja', bank_png(cj, b, mark))]))
    sections.append(('tiles', 'Tiles (CHR)', 'Every 1 KB CHR bank that differs from the original. Tiles that changed have a red frame. Colors are only for viewing. The ROM now has 256 KB of CHR: banks 128 and up hold copies of the original tiles, used when the language is set to English.',
                     ('Bank', 'Original', 'Japanese version'), trows))
except FileNotFoundError:
    pass

# 0. スクリーンショット (shots.mjs で 撮った 元と 日本語版の 同じ 場面)。いちばん 上に 置く
SHOTS = [('01_title', 'Title screen'), ('02_prologue', 'Prologue (English is also shown)'), ('03_dialog1', 'Dialog window'),
         ('04_dialog2', 'Dialog window (katakana from the window-only bank 26)'), ('05_pause', 'Pause screen map (area name)'),
         ('06_paper', 'Pause screen: reading a collected paper'), ('07_title_continue', 'Title screen with save data'),
         ('08_erase', 'Title screen: erase save data'), ('09_credits', 'Credits (lowercase English kept)'),
         ('10_alex', 'Dialog: Alex in the temple nave'), ('11_mermaid', 'Dialog: Mermaid Vale'), ('12_sign', 'Sign'), ('13_screen', 'Screen message'),
         ('14_program', 'Console: a short program'), ('15_opcodes', 'Console: instruction menu'),
         ('16_fake1', 'Corrupted console screen: FATAL ERROR (now in Japanese), CORE DUMP'), ('17_fake2', 'Corrupted console screen: END THIS, PLEASE (now in Japanese)')]
srows = []
for key, label in SHOTS:
    fe, fj = (os.path.join(HERE, 'shots', f'{key}_{l}.png') for l in ('en', 'ja'))
    if not (os.path.exists(fe) and os.path.exists(fj)): continue
    im = lambda f: '<img class="shot" alt="" src="data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode() + '">'
    srows.append(row([('id', esc(label)), ('en', im(fe)), ('ja', im(fj))]))
if srows:
    sections.insert(0, ('shots', 'Screenshots', 'The same scenes in the original and the Japanese version, taken in an emulator with the same button presses (ja/shots.mjs). Later scenes start from the debug start menu built into the game.',
                        ('Scene', 'Original', 'Japanese version'), srows))

# 0a. せってい: 4 とおりの 言葉の 設定で 同じ 場面 (shots.mjs の lang つき)
LANGS = [('a8', 'JPN', 'JPN'), ('aa', 'JPN', 'ENG'), ('a9', 'ENG', 'JPN'), ('ab', 'ENG', 'ENG')]
SSHOTS = [('settings', 'Settings screen'), ('title', 'Title screen'), ('dialog', 'Dialog window'), ('manual', 'CPU manual p.3 (instruction names in a text)'),
          ('program', 'Console: a short program'), ('opcodes', 'Console: instruction menu'), ('fake2', 'Corrupted console screen')]
lrows = []
for key, label in SSHOTS:
    lrows.append(f'<tr class="g"><th colspan="4">{esc(label)}</th></tr>')
    lrows.append(row([('ja', f'<div class="cap">Menu,Talk: <b>{w}</b> / ProgramCode: <b>{c}</b></div>' + im(os.path.join(HERE, 'shots', f'set_{l}_{key}.png'))) for l, w, c in LANGS]))
sections.insert(0, ('settings', 'Settings (language)', 'The title menu has a new Settings screen. It sets the language of the menus and dialog (Menu,Talk) and of the machine instruction names (ProgramCode) separately, so there are four combinations. '
                    'The same scenes in each one, taken in an emulator. The settings screen itself also changes language. Everything is Japanese at first; ENG + ENG shows the original English text and tiles.',
                    tuple(f'Menu,Talk: {w} ProgramCode: {c}' for _, w, c in LANGS), lrows))

# 0b. 機械の 図 (ダイアグラム)。名前の 字も 絵の 一部なので 元の まま
DPAL = [(0, 0, 0), (96, 96, 96), (170, 170, 170), (255, 255, 255)]
def ahi_png(path, k=3):
    L = [l for l in open(path).read().split('\n')[1:] if l.strip() and ';' not in l]
    w, h = len(L[0]), len(L)
    px = [DPAL[int(L[y // k][x // k], 16) & 3] for y in range(h * k) for x in range(w * k)]
    return '<img class="dg" alt="" src="data:image/png;base64,' + base64.b64encode(png(w * k, h * k, px)).decode() + '">'
DNAME = {   # 絵の 中の 名前 (英語 → 日本語版)。build/ja_diagrams.py と 同じ
    'ammo': ('AMMORACK', 'ダンヤク'), 'blaster': ('BLASTER', 'ブラスター'), 'boiler': ('BOILER', 'ボイラー'), 'bridge': ('BRIDGE', 'ハシ'),
    'cannon': ('CANNON', 'タイホウ'), 'carriage': ('CARRIAGE', 'ダイシャ'), 'conveyor': ('CONVEYOR', 'コンベア'), 'crane': ('CRANE', 'クレーン'),
    'debugger': ('DEBUGGER', 'デバッガ'), 'drums': ('DRUMS', 'ドラム'), 'emitter': ('EMITTER', 'ハッシャキ'), 'field': ('FIELD', 'フィールド'),
    'hoist': ('HOIST', 'マキアゲ'), 'jet': ('JET', 'ジェット'), 'laser': ('LASER', 'レーザー'), 'launcher': ('LAUNCHER', 'ランチャー'), 'lift': ('LIFT', 'リフト'),
    'minigun': ('MINIGUN', 'ミニガン'), 'multiplexer': ('MULTIPLEX', 'キリカエ'), 'organ': ('ORGAN', 'オルガン'), 'pump': ('PUMP', 'ポンプ'),
    'reloader': ('RELOADER', 'タマコメ'), 'rotor': ('ROTOR', 'ローター'), 'semaphore': ('SEMAPHORE', 'シンゴウキ'), 'trolley': ('TROLLEY', 'トロッコ'),
    'trombone': ('TROMBONE', 'ラッパ'), 'winch': ('WINCH', 'ウインチ')}
drows = []
for f in sorted(glob.glob(os.path.join(SRC_JA, 'src', 'tiles', 'diagram_*.ahi'))):
    k = os.path.basename(f)[8:-4]; en, ja = DNAME[k.split('_')[0]]
    drows.append(row([('id', esc(k) + '<br>' + esc(f'{en} → {ja}')), ('en', ahi_png(os.path.join(SRC_EN, 'src', 'tiles', os.path.basename(f)))), ('ja', ahi_png(f))]))
if drows:
    sections.insert(2, ('diagrams', 'Machine diagrams (pictures)', 'The picture on the right side of a console. The machine name is drawn inside this 32x32 picture in a tiny font. In the Japanese version the name is redrawn in katakana with the 5x5 Nostalgia (TEN in) font by Rwi (booth.pm/ja/items/4442315, M+ font license), by build/ja_diagrams.py. Shown 3x.',
                        ('File', 'Original', 'Japanese version'), drows))

# ---- HTML ----
n_dlg = len(ORDER)
toc = '<option value="">Jump to section…</option>' + ''.join(f'<option value="{sid}">{esc(t)}</option>' for sid, t, *_ in sections)
body = ''
for sid, title, intro, head, rows in sections:
    cols = ''.join(f'<th>{esc(h)}</th>' for h in head)
    n = len([r for r in rows if not r.startswith('<tr class="g')])
    body += (f'<section id="{sid}"><h2>{esc(title)} <small>{n}</small></h2>'
             f'<p class="i">{esc(intro)}</p><table id="t-{sid}" class="c{len(head)}"><thead><tr>{cols}</tr></thead><tbody>{"".join(rows)}</tbody></table></section>')

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Annalog — Japanese translation side by side</title>
<meta name="robots" content="noindex">
<style>
:root {{ --bg: #f7f4ec; --card: #fff; --ink: #24211c; --dim: #6d665a; --line: #e2dccd; --accent: #8c1d1d; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--ink); font: 15px/1.55 system-ui, -apple-system, "Segoe UI", sans-serif; }}
header {{ max-width: 1180px; margin: 0 auto; padding: 28px 20px 8px; }}
h1 {{ font-size: 26px; margin: 0 0 6px; }} h1 span {{ color: var(--accent); }}
.lead {{ color: var(--dim); max-width: 760px; margin: 0 0 12px; }}
.lead a {{ color: var(--accent); }}
nav {{ position: sticky; top: 0; z-index: 5; background: rgba(247,244,236,.96); backdrop-filter: blur(4px); border-bottom: 1px solid var(--line); }}
nav .in {{ max-width: 1180px; margin: 0 auto; padding: 8px 20px; display: flex; gap: 10px; align-items: center; font-size: 14px; }}
nav select, nav input {{ padding: 7px 10px; border: 1px solid var(--line); border-radius: 8px; font: inherit; background: #fff; color: var(--ink); }}
nav select {{ min-width: 260px; cursor: pointer; }} nav input {{ width: 260px; }}
main {{ max-width: 1180px; margin: 0 auto; padding: 0 20px 60px; }}
section {{ margin-top: 30px; scroll-margin-top: 70px; }}
h2 {{ font-size: 19px; margin: 0 0 2px; }} h2 small {{ color: var(--dim); font-weight: 400; font-size: 13px; }}
.i {{ color: var(--dim); margin: 0 0 10px; font-size: 13.5px; }}
table {{ width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; table-layout: fixed; }}
th, td {{ text-align: left; vertical-align: top; padding: 8px 12px; border-top: 1px solid var(--line); }}
thead th {{ background: #efe9db; font-size: 12px; text-transform: uppercase; letter-spacing: .04em; color: var(--dim); border-top: 0; }}
table.c4 th:nth-child(1) {{ width: 19%; }} table.c4 th:nth-child(2), table.c4 th:nth-child(3) {{ width: 28%; }}
table.c3 th:nth-child(1), table.c3 th:nth-child(2) {{ width: 34%; }} table.c2 th:nth-child(1) {{ width: 50%; }}
tr.g th {{ background: #f6f1e4; color: var(--accent); font-size: 13px; }}
td.id {{ font: 12px/1.5 ui-monospace, Menlo, Consolas, monospace; color: var(--dim); overflow-wrap: anywhere; }}
.t {{ white-space: pre-wrap; font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 13.5px; }}
td.ja .t {{ font-family: "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Yu Gothic", sans-serif; font-size: 15px; }}
.t.r {{ color: #4d473d; font-size: 13px; }}
img.shot {{ width: 100%; max-width: 512px; image-rendering: pixelated; display: block; border-radius: 4px; }}
table#t-shots th:nth-child(1) {{ width: 20%; }} table#t-shots th:nth-child(2), table#t-shots th:nth-child(3) {{ width: 40%; }}
table#t-shots td.id {{ font: 14px/1.5 system-ui, sans-serif; color: var(--ink); }}
table#t-settings thead {{ display: none; }} table#t-settings, table#t-settings tbody, table#t-settings tr.g, table#t-settings tr.g th {{ display: block; width: 100%; }}
table#t-settings tr:not(.g):not(.hide) {{ display: grid; grid-template-columns: repeat(4, 1fr); }}
table#t-settings td {{ padding: 8px; border: 0; }} table#t-settings img.shot {{ width: 256px; }} .cap {{ font-size: 12px; color: var(--dim); margin-bottom: 4px; }} .cap b {{ color: var(--accent); }}
img.chr {{ width: 100%; image-rendering: pixelated; display: block; border-radius: 4px; }}
img.dg {{ width: 96px; image-rendering: pixelated; display: block; }} table#t-diagrams th:nth-child(1) {{ width: 30%; }}
table#t-tiles th:nth-child(1) {{ width: 24%; }} table#t-tiles th:nth-child(2), table#t-tiles th:nth-child(3) {{ width: 38%; }}
table#t-tiles td.id {{ font: 13px/1.5 system-ui, sans-serif; color: var(--ink); }}
.yn {{ display: inline-block; margin-top: 4px; font-size: 11px; color: var(--accent); border: 1px solid #e6c9c9; border-radius: 999px; padding: 0 8px; }}
tr.hide {{ display: none; }}
footer {{ max-width: 1180px; margin: 0 auto; padding: 0 20px 40px; color: var(--dim); font-size: 13px; }}
@media (max-width: 1170px) {{ table#t-settings tr:not(.g):not(.hide) {{ grid-template-columns: repeat(2, 1fr); }} }}
@media (max-width: 760px) {{
  table, thead, tbody, tr, td {{ display: block; width: 100% !important; }} thead {{ display: none; }}
  tr {{ border-top: 1px solid var(--line); padding: 6px 0; }} td {{ border: 0; padding: 3px 12px; }}
  table#t-settings img.shot {{ width: 100%; }} table#t-settings tr:not(.g):not(.hide) {{ grid-template-columns: 1fr; }}
  nav .in {{ flex-wrap: wrap; gap: 8px; }} nav select, nav input {{ width: 100%; min-width: 0; }}
  section {{ scroll-margin-top: 110px; }}
}}
</style></head><body>
<header>
<h1>Annalog <span>—</span> Japanese translation, side by side</h1>
<p class="lead">Every piece of English text in <a href="https://mdsteele.games/annalog/">Annalog</a> by Matthew D. Steele, next to the unofficial Japanese translation, made with the original author's permission
(<a href="https://8bit-hub.satoru.net/run/annalog_ja">play it</a>, <a href="https://git.satoru.net/8bit-hub/source/tree/permitted/Annalog/">source</a>).
All {n_dlg} messages from the text files, plus screenshots, names, places, upgrades, menus, and the changed tiles.</p>
<p class="lead">The translation uses only kana (no kanji), with spaces between phrases.
Line breaks are the same as on screen.</p>
</header>
<nav><div class="in"><select id="toc" aria-label="Jump to section">{toc}</select><input id="q" type="search" placeholder="Search English, Japanese or ID…" aria-label="Search"></div></nav>
<main>{body}</main>
<footer>Generated from the source by <code>permitted/Annalog/ja/compare.py</code>. Annalog is GPL v3; this translation is unofficial and is not made by the original author.</footer>
<script>
const toc = document.getElementById('toc');
toc.addEventListener('change', () => {{ if (toc.value) location.hash = toc.value; }});
const syncToc = () => {{ const id = location.hash.slice(1); toc.value = [...toc.options].some(o => o.value === id) ? id : ''; }};
addEventListener('hashchange', syncToc); syncToc();
const q = document.getElementById('q');
q.addEventListener('input', () => {{ const v = q.value.trim().toLowerCase();
  document.querySelectorAll('tbody tr:not(.g)').forEach(tr => tr.classList.toggle('hide', !!v && !tr.textContent.toLowerCase().includes(v))); }});
</script>
</body></html>
'''
open(OUT, 'w', encoding='utf-8').write(page)
print(OUT, len(page), 'bytes;', 'glossary', len(glr), 'areas', len(areas), 'upgrades', len(ups), 'menus', len(menu), 'kept', len(kept))
