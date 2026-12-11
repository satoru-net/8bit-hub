# 日本語版: 機械の 図 (src/tiles/diagram_*.ahi) の 上の 名前を カタカナに 描きかえる。
# フォント: 「5x5 ノスタルジア 点中」(Rwi さん、M+ FONT LICENSE と 同じ ライセンス、https://booth.pm/ja/items/4442315)
# 使い方: python3 build/ja_diagrams.py "5x5 ノスタルジア　 点中.ttf"   (元の 英語の 絵から 作り直す)
import glob, os, subprocess, sys
from PIL import Image, ImageFont, ImageDraw
F = ImageFont.truetype(sys.argv[1], 12)
TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = {'ammo': 'ダンヤク', 'blaster': 'ブラスター', 'boiler': 'ボイラー', 'bridge': 'ハシ', 'cannon': 'タイホウ', 'carriage': 'ダイシャ',
        'conveyor': 'コンベア', 'crane': 'クレーン', 'debugger': 'デバッガ', 'drums': 'ドラム', 'emitter': 'ハッシャキ', 'field': 'フィールド',
        'hoist': 'マキアゲ', 'jet': 'ジェット', 'laser': 'レーザー', 'launcher': 'ランチャー', 'lift': 'リフト', 'minigun': 'ミニガン',
        'multiplexer': 'キリカエ', 'organ': 'オルガン', 'pump': 'ポンプ', 'reloader': 'タマコメ', 'rotor': 'ローター', 'semaphore': 'シンゴウキ',
        'trolley': 'トロッコ', 'trombone': 'ラッパ', 'winch': 'ウインチ'}
for path in sorted(glob.glob(os.path.join(TOP, 'src', 'tiles', 'diagram_*.ahi'))):
    k = os.path.basename(path)[8:-4]
    orig = subprocess.run(['git', 'show', 'd267768:src/tiles/' + os.path.basename(path)], cwd=TOP, capture_output=True, text=True, check=True).stdout
    L = orig.split('\n'); first = next(i for i, l in enumerate(L) if i and l.strip() and ';' not in l)
    px = [list(l) for l in L[first:first + 32]]
    im = Image.new('L', (80, 12), 0); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((0, -5), NAME[k.split('_')[0]], font=F, fill=255)
    w = im.getbbox()[2]; assert w <= 32, k; x0 = (32 - w) // 2
    keep = set(range(26, 32)) if k == 'jet' else set()   # jet は 右上に 絵が ある
    for y in range(1, 6):
        for x in range(32):
            if x not in keep: px[y][x] = '0'
    for y in range(8):
        for x in range(32):
            if im.getpixel((x - x0, y)) if 0 <= x - x0 < 80 else 0:
                assert px[y][x] == '0', (k, x, y); px[y][x] = '3'
    L[first:first + 32] = [''.join(r) for r in px]
    open(path, 'w').write('\n'.join(L))
    print(k, NAME[k.split('_')[0]])
