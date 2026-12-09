# Air Hockey (Brandon Thacker、MIT) の CPU が 止まる バグを 直す パッチ (非公式)。
# 元の ROM だけを 読む。作者からは 2026-12-09 に メールで 改造の 許可を もらった。
# usage: python3 airhockey_fix.py [out.nes]
#
# バグ
#  - predict_puck_position() (src/air_hockey_drone.fab) は 円ばんの x を SF (符号つき 8.8、-128〜127.99) に して、
#    clamp_sf(x, 79, 177) で コートの 中に おさめる。x が 128 以上 (コートの 右 半分) だと 負の 数に なり、
#    177 も 負に なるので、いつも 79 (左の かべ) が かえる。
#  - それで CPU は 右 半分で 止まった 円ばんを 打ちに 行けず、左の かべの 前で 止まった ままに なる
#    (円ばんが CPU 側に あると プレイヤーは とどかないので、ゲームが すすまない)
# 直しかた
#  - x の clamp の 2 か所 (P2 と P1 の 道) の jsr clamp_sf を、同じ 引数 ($1F/$20 = 値、$21/$22 = 最小、$23/$24 = 最大、
#    こたえは $23/$24) で 符号なしで くらべる 小さな 手続きに 向ける。手続きは PRG の さいごの 空き ($FF20〜) に 置く。
#    y の clamp や ほかの clamp_sf は そのまま
import sys, os, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROM = os.path.join(HERE, '..', 'original', 'airhockey.nes')
MD5 = 'a54d650449a987f389cad8ac4da3c90e'
P = 16
off = lambda a: a - 0x8000 + P
CLAMP_SF, UCLAMP = 0xfc53, 0xff20
SITES = (0xd4c5, 0xd510)                       # x の clamp_sf(x, 79, 177) を よぶ ところ
UCLAMP_CODE = bytes([
    0xa5, 0x23, 0xc5, 0x1f, 0xa5, 0x24, 0xe5, 0x20,  # 最大 - 値
    0x90, 0x12,                                      # bcc: 値 > 最大 なら 最大 ($23/$24 そのまま) を かえす
    0xa5, 0x1f, 0xc5, 0x21, 0xa5, 0x20, 0xe5, 0x22,  # 値 - 最小
    0xb0, 0x09,                                      # bcs: 値 >= 最小 なら 値を かえす
    0xa5, 0x21, 0x85, 0x23, 0xa5, 0x22, 0x85, 0x24, 0x60,   # 最小を かえす
    0xa5, 0x1f, 0x85, 0x23, 0xa5, 0x20, 0x85, 0x24, 0x60])  # 値を かえす

def apply(d):
    for a in SITES:
        assert d[off(a) - 10:off(a) + 3] == bytes([0xa2, 0x4f, 0x86, 0x22, 0x85, 0x23, 0xa2, 0xb1, 0x86, 0x24, 0x20, CLAMP_SF & 255, CLAMP_SF >> 8]), hex(a)
        d[off(a) + 1] = UCLAMP & 255; d[off(a) + 2] = UCLAMP >> 8
    assert not any(d[off(UCLAMP):off(UCLAMP) + len(UCLAMP_CODE)])
    d[off(UCLAMP):off(UCLAMP) + len(UCLAMP_CODE)] = UCLAMP_CODE

if __name__ == '__main__':
    OUT = sys.argv[1] if len(sys.argv) > 1 else 'airhockey.nes'
    d = bytearray(open(ROM, 'rb').read())
    assert hashlib.md5(d).hexdigest() == MD5, '元の ROM が ちがう'
    apply(d)
    open(OUT, 'wb').write(d)
    print('なおした: jsr $%04X → $%04X (%s)、手続き %d バイト ($%04X〜)' % (CLAMP_SF, UCLAMP, ', '.join('$%04X' % a for a in SITES), len(UCLAMP_CODE), UCLAMP))
