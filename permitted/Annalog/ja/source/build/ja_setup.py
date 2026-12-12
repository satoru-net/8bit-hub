#!/usr/bin/env python3
# 日本語版の 下ごしらえ: かなの タイル (ahi) を 作る。text2asm.py と 同じ 表 (build/kana.py) を 使う。
# かなの 字形は 美咲ゴシック第2 (門真なむ氏、自由に 使える フォント) の 8x8。
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from kana import BANK_KANA, LOW_KANA
FONT = json.load(open(os.path.join(os.path.dirname(__file__), 'misaki8.json'), encoding='utf-8'))
def img(ch):
    return '\n'.join(''.join('3' if (row >> (7 - x)) & 1 else '0' for x in range(8)) for row in FONT[ch])
import subprocess
def read_ahi(path):
    # いつも 元の (改造前の d267768 の) ファイルから 作る
    parts = subprocess.run(['git', 'show', 'd267768:' + path], capture_output=True, text=True, check=True).stdout.rstrip('\n').split('\n\n')
    return parts[0], parts[1], parts[2:]
def write_ahi(path, head, pal, imgs):
    head = ' '.join(('i%d' % len(imgs)) if w.startswith('i') and w[1:].isdigit() else w for w in head.split(' '))
    open(path, 'w').write(head + '\n\n' + pal + '\n\n' + '\n\n'.join(imgs) + '\n')
T = 'src/tiles/'
# 題名の 画面: メニューは スプライト ($00-$0f)、けす 確認の 文は BG ($b0-$b6)
TITLE_OBJ = 'つ゛きからはしめスタッフやるけす'
TITLE_BG = '゛をけしますかセフ'   # セーブを けしますか? (セ フ も ここに: 題名の 画面は かなの bank に しない)
h, p, im = read_ahi(T + 'font_upper.ahi'); assert len(im) == 64
write_ahi(T + 'font_upper_ja.ahi', h, p, [img('ュ')] + im[1:])   # $40 '`' -> ュ (窓の 中と 地図の 画面だけ)
write_ahi(T + 'font_kana.ahi', h, p, [img(c) for c in BANK_KANA])              # $80-$bf (会話の わくの 中だけ)
h, p, im = read_ahi(T + 'font_lower.ahi'); assert len(im) == 32
write_ahi(T + 'font_lower_ja.ahi', h, p, [img(c) for c in LOW_KANA[2:]] + im[26:])  # $20-$39 (英小文字の 場所)。$3a-$3f は わくの タイル。窓の 中だけ (font_lower は 元の まま)
h, p, im = read_ahi(T + 'terrain_shared_1.ahi'); assert len(im) == 16 and set(''.join(im[14:]).replace('\n', '')) <= {'0'}
write_ahi(T + 'terrain_shared_1_ja.ahi', h, p, im[:10] + [img('・'), img('、'), img('。'), img('ャ')] + [img(c) for c in LOW_KANA[:2]])   # $1a ・ $1b 、 $1c 。 $1d ャ (窓の 中では 地形を 出さない)、$1e $1f (空いて いた 2 つ)。窓の 中だけ
h, p, _ = read_ahi(T + 'font_upper.ahi')
write_ahi(T + 'title_ja_obj.ahi', h, p, [img(c) for c in TITLE_OBJ])
write_ahi(T + 'title_set_obj.ahi', h, p, [img(c) for c in 'せってい'])   # 題名の 画面の「せってい」
write_ahi(T + 'title_ja_bg.ahi', h, p, [img(c) for c in TITLE_BG])
# 地図の 画面: CHR00 の $01-$1d に かな 29 字 (地形の タイルは この 画面では 使わない)
PAUSE_KANA = 'こた゛いのとしちかはさひうょつにわんきおろやすけえてまゅク'
blank = '\n'.join(['00000000'] * 8)
write_ahi(T + 'pause_ja.ahi', h, p, [blank] + [img(c) for c in PAUSE_KANA] + [img(c) for c in LOW_KANA[:2]])
