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
# (せってい版) 文は 4 とおり: Ja 日本語 ($20)、En 元の 英語 ($28)、Jx 日本語で 命令の 名前だけ 元の まま ($30)、Ej 英語で 命令の 名前だけ 日本語 ($38)。
# 名前の 番地 (bank 1,3,5) に 4 つの 文の 番地が ならぶ。
def byte(bank, addr): return rom[bank * 0x2000 + addr - 0xa000]
def dec(bank, addr):
    o = []
    while True:
        a = byte(bank, addr); addr += 1
        if (1 <= a < 0x1b) or (0xc0 <= a < 0xfd):
            idx = (a + 60) if a < 0x1b else (a & 0x3f)
            p = [byte(bank, 0xa000 + 2 * idx), byte(bank, 0xa000 + 2 * idx + 1)]
            o += p
            if p[1] > 0xfd: break
        else:
            o.append(a)
            if a > 0xfd: break
    return o
def read(path):
    cur = None; ents = {}
    if not os.path.exists(path): return ents
    for l in open(path, encoding='utf-8'):
        l = l.rstrip('\n')
        if cur is None:
            if l.startswith('@'): cur = l[1:]; ents[cur] = []
        else:
            ents[cur].append(l)
            if l.endswith('#') or l.endswith('%'): cur = None
    return ents
bad = 0
for k, (v, mask) in enumerate((('Ja', 0x20), ('En', 0x28), ('Jx', 0x30), ('Ej', 0x38))):
    n = skip = 0
    for t, bank in ((0, 1), (1, 3), (2, 5)):
        ents = read(f'src/text/text{t}.txt')
        if v[0] == 'J': ents.update(read(f'ja/text{t}.txt'))
        if v == 'Jx': ents.update(read(f'ja/text{t}_code.txt'))
        if v == 'Ej': ents.update(read(f'ja/text{t}_en_code.txt'))
        for name, lines in ents.items():
            n += 1
            at = lab[f'DataA_Text{t}_{name}_u8_arr'] + 2 * k
            got = dec(bank | mask, byte(bank, at) | byte(bank, at + 1) << 8)
            exp = []
            for j, L in enumerate(lines):
                if j: exp.append(0xfd)
                for part in re.split(r'(\{[^}]*\}|\[[^]]*\])', L):
                    if part[:1] in ('{', '['): exp.append(None if part[0] == '{' else 'pair'); continue
                    for c in part:
                        for d in (c if v[0] == 'E' and ord(c) < 0x80 else norm(c)):
                            exp.append({'#': 0xfe, '%': 0xff}.get(d) if d in '#%' else cm[d])
            if 'pair' in exp: skip += 1; continue
            if len(got) != len(exp) or any(e is not None and e != g for e, g in zip(exp, got)):
                bad += 1
                if bad < 4: print('NG', v, name, exp[:30], got[:30])
    print(v, n, 'messages,', skip, 'skipped')
print(bad, 'mismatches')
sys.exit(1 if bad else 0)
