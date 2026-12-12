# かなと タイル番号の 表 (日本語版)。text2asm.py と ja_setup.py が 使う。
import unicodedata
BANK_KANA = list('あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをんっゃゅょ゛゜アイウエオカキクケコサシ')
LOW_KANA = list('スセソタチツテトナニネノハヒフホマミムメモラルレロワンッ')
assert len(BANK_KANA) == 64 and len(LOW_KANA) == 28
TILE = {c: 0x80 + i for i, c in enumerate(BANK_KANA)}
TILE.update({c: 0x1e + i for i, c in enumerate(LOW_KANA)})
TILE['ュ'] = 0x40   # 窓の 中と 地図の 画面だけ: font_upper_ja の '`' の 場所
TILE['ャ'] = 0x1d   # 窓の 中だけ: terrain_shared_1_ja の $1d (文の $1d は 組に 使わない)
TILE['。'] = 0x1c   # 窓の 中だけ: terrain_shared_1_ja の $1c (文の $1c も 組に 使わない)
TILE['、'] = 0x1b   # 窓の 中だけ: terrain_shared_1_ja の $1b (文の $1b も 組に 使わない)
TILE['・'] = 0x1a   # 窓の 中だけ: terrain_shared_1_ja の $1a (文の $1a も 組に 使わない)
ALIAS = {'ヤ': 'や', 'ユ': 'ゆ', 'ヨ': 'よ', 'ョ': 'ょ', 'ヘ': 'へ', 'リ': 'り', 'ヌ': 'ぬ', 'ヲ': 'を', 'ー': '-', '！': '!', '？': '?', '　': ' ', '〜': '-', '「': "'", '」': "'", '…': '・・',
         'ぁ': 'あ', 'ぃ': 'い', 'ぅ': 'う', 'ぇ': 'え', 'ぉ': 'お', 'ァ': 'ア', 'ィ': 'イ', 'ゥ': 'ウ', 'ェ': 'エ', 'ォ': 'オ', 'ヴ': 'ウ゛'}
def norm(ch):
    """1 文字を、ゲームで 出せる 文字の ならびに 直す (だく点は 1 文字ぶん 使う)。"""
    if 'a' <= ch <= 'z': return ch.upper()
    if ch in ALIAS: return ''.join(norm(c) if c != ch else c for c in ALIAS[ch])
    if ch in TILE or ord(ch) < 0x80: return ch
    d = unicodedata.normalize('NFD', ch)
    if len(d) == 2 and d[1] in '゙゚':
        return norm(d[0]) + ('゛' if d[1] == '゙' else '゜')
    raise ValueError('出せない 文字: %r' % ch)
