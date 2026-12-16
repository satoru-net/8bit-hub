# 2048-nes (mmuszkow, d0b2841) の バグを 直す。作者の メール (2026-12-16) の 5 つ + check_state。
# usage: python3 fix2048.py <original/2048.c> <out 2048.c>
import sys
raw = open(sys.argv[1], newline='').read()
CRLF = '\r\n' in raw
src = raw.replace('\r\n', '\n')   # 元は CRLF。書く ときに もどす
def rep(old, new, count=1):
    global src
    n = src.count(old)
    assert n == count, (n, old[:80])
    src = src.replace(old, new)

# 1. move(PAD_DOWN) の 2 つめの 合体: 印を 付ける マスと、つめる 行が まちがって いた
rep("""                    map[2][j]++;
                    map[3][j] |= NOTIFY_FLAG;
                    map[1][j] = map[0][j];
                    map[1][j] = 0;""",
"""                    map[2][j]++;
                    map[2][j] |= NOTIFY_FLAG;
                    map[1][j] = map[0][j];
                    map[0][j] = 0;""")

# 2. 1 列で 2 回 合体 ([2,2,2,2] -> [4,4,0,0])。はしの 2 枚が 合体 したら、つめた あとの 次の 2 枚も 見る。
#    「merge first possible」の 1 つめの if の あとの else を とるだけ (2 つめ・3 つめの 比べは もとの まま)
import re
pat = re.compile(r"(// merge first possible\n(\s*)if\(MAP_VAL\((map\[[^\]]+\]\[[^\]]+\])\) != 0 .*?ret = 1;\n\s*)\} else if\(", re.S)
src, n = pat.subn(lambda m: m.group(1) + "}\n" + m.group(2) + "// 2nd merge in the same line (e.g. [2,2,2,2] -> [4,4,0,0])\n" + m.group(2) + "if(", src)
assert n == 4, n

# 3. NEW の 表示時間: ループが 画面の 1 コマを 待たずに 回るので、15 回 数えても 一瞬で 消えて いた。1 コマ 待つ
rep("    //ppu_wait_nmi();\n}", "    ppu_wait_nmi(); // one frame per count, so the notification stays for 15 frames\n}")

# 4. 使って いない スプライトは (0,0) では なく 画面の 外 (y=240) へ
rep("""                oam_buff = oam_spr(0, 0, 0, 0, oam_buff);
                oam_buff = oam_spr(0, 0, 0, 0, oam_buff);""",
"""                oam_buff = oam_spr(0, 240, 0, 0, oam_buff); // off screen
                oam_buff = oam_spr(0, 240, 0, 0, oam_buff);""")

# 5. やり直す ときに prev_map を リセット (ありえない 値に して 16 マス 全部 描き直す)
rep("""        memfill(map, 0, MAP_SIZE);
        oam_clear();""",
"""        memfill(map, 0, MAP_SIZE);
        memfill(prev_map, 0xFF, MAP_SIZE); // force a full redraw of the board
        oam_clear();""")

# 6. check_state: 空きが あっても、2048 が できたら すぐ 勝ち
rep("""    if(count_empty() != 0) return NO_CHANGE;
    for(i=0; i<MAP_H; i++)
        for(j=0; j<MAP_W; j++)
            if(MAP_VAL(map[i][j]) == 11) return GAME_WON; // "2048"
""",
"""    for(i=0; i<MAP_H; i++)
        for(j=0; j<MAP_W; j++)
            if(MAP_VAL(map[i][j]) == 11) return GAME_WON; // "2048"
    if(count_empty() != 0) return NO_CHANGE;
""")
open(sys.argv[2], 'w', newline='').write(src.replace('\n', '\r\n') if CRLF else src)
print('ok')
