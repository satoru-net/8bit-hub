#!/usr/bin/env python3
# 日本語版の 検査: 組み立てた ROM から、ゲームと 同じ 手順で 全部の 文を 取り出し、ja/ の 訳と くらべる。
import re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kana import TILE, norm
rom = open('out/annalog.nes', 'rb').read()[16:]
lab = {}
for l in open('out/annalog.labels.txt'):
    p = l.split()
    if len(p) >= 3: lab[p[2].lstrip('.')] = int(p[1], 16)
cm = {}
for m in re.finditer(r'^\.CHARMAP \$([0-9a-f]+), \$([0-9a-f]+)', open('src/charmap.inc').read(), re.M):
    cm[chr(int(m.group(1), 16))] = int(m.group(2), 16)
cm.update(TILE)
tab = lab['DataA_Text0_Strings_u8_arr2_arr'] - 0xa000
def dec(bank, addr):
    b = rom[bank * 0x2000:(bank + 1) * 0x2000]; o = []; i = addr - 0xa000
    while True:
        a = b[i]; i += 1
        if (1 <= a < 0x1e) or (0xc0 <= a < 0xfd):
            idx = (a + 60) if a < 0x1e else (a & 0x3f)
            p = b[tab + 2 * idx:tab + 2 * idx + 2]
            o.append(p[0]); o.append(p[1])
            if p[1] > 0xfd: break
        else:
            o.append(a)
            if a > 0xfd: break
    return o
bad = n = 0
for t, bank in ((0, 1), (1, 3), (2, 5)):
    cur = None; ents = {}
    for l in open(f'ja/text{t}.txt', encoding='utf-8'):
        l = l.rstrip('\n')
        if cur is None:
            if l.startswith('@'): cur = l[1:]; ents[cur] = []
        else:
            ents[cur].append(l)
            if l.endswith('#') or l.endswith('%'): cur = None
    for name, lines in ents.items():
        n += 1
        if '{' in ''.join(lines) or '[' in ''.join(lines): continue
        exp = []
        for k, L in enumerate(lines):
            if k: exp.append(0xfd)
            for c in L:
                for d in norm(c):
                    exp.append({'#': 0xfe, '%': 0xff}.get(d) if d in '#%' else cm[d])
        got = dec(bank, lab[f'DataA_Text{t}_{name}_u8_arr'])
        if got != exp:
            bad += 1
            if bad < 4: print('NG', name, exp[:30], got[:30])
print(n, 'messages,', bad, 'mismatches')
sys.exit(1 if bad else 0)
