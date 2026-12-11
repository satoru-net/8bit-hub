#!/usr/bin/env python3
# Annalog (Matthew D. Steele、GPL v3) 日本語版 (非公式) を ソースから 組み立てる。
# usage: python3 ja/annalog_ja.py [out.nes]
#
# Annalog は ROM を 書きかえる のでは なく、ソースを 直して 組み立てなおす (GPL v3)。
#  1. original/ (作者の ソース、コミット d267768) を 組み立て、8BIT-HUB の 元の ROM
#     (original/annalog.nes、md5 d84005749c8c64650bdb21df8e7956ae) と 同じ に なるか 確かめる。
#     d267768 は v1.0.0 から Makefile だけ ちがう ので、GIT_REV=v1.0.0 で 組み立てる。
#  2. ja/source/ (日本語版の ソース 全部) を 組み立てる。md5 833fe9c24358148afe651d0c63233042 に なる。
#  3. ja/source/build/ja_check.py で、ROM の 中の 文が ja/source/ja/*.txt の 訳と 合うか 調べる。
# どちらも 一時 フォルダに 写して から 組み立てる ので、この フォルダは よごれない。
# いる もの: cc65 (ca65 / ld65、V2.19 で 確かめた)、make、gcc (C の 道具)、python3。
# cc65 が PATH に ない ときは 環境変数 CC65_BIN に bin の 場所を 入れる。
import sys, os, shutil, subprocess, hashlib, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(HERE)
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'annalog_ja.nes')
MD5_ORIG = 'd84005749c8c64650bdb21df8e7956ae'
MD5_JA = '59eb78e36676fdac961dfc89f3c3ac7d'   # 2026-12-12: タイムの 字、はい/いいえ、こわれた 機械の 画面、7ねんご、... (点 3 つ)
md5 = lambda b: hashlib.md5(b).hexdigest()

env = dict(os.environ)
for b in (env.get('CC65_BIN'), '/root/tools/cc65/bin'):
    if b and os.path.exists(os.path.join(b, 'ca65')):
        env['PATH'] = b + os.pathsep + env['PATH']; break
assert shutil.which('ca65', path=env['PATH']), 'cc65 (ca65) が ない'

def build(src, *args):
    tmp = tempfile.mkdtemp(prefix='annalog-')
    try:
        work = os.path.join(tmp, 'src')
        shutil.copytree(src, work, ignore=shutil.ignore_patterns('out', '*.nes', '.git'))
        subprocess.run(['make', '-j4', 'out/annalog.nes'] + list(args), cwd=work, env=env, check=True,
                       stdout=subprocess.DEVNULL)
        rom = open(os.path.join(work, 'out', 'annalog.nes'), 'rb').read()
        check = os.path.join(work, 'build', 'ja_check.py')
        if os.path.exists(check):
            subprocess.run([sys.executable, check], cwd=work, env=env, check=True)
        return rom
    finally:
        shutil.rmtree(tmp)

orig = open(os.path.join(TOP, 'original', 'annalog.nes'), 'rb').read()
assert md5(orig) == MD5_ORIG, '元の ROM が ちがう'
rom0 = build(os.path.join(TOP, 'original'), 'GIT_REV=v1.0.0')
assert md5(rom0) == MD5_ORIG, '作者の ソースから 元の ROM が できない: ' + md5(rom0)
print('original/ のソース -> 元の ROM と 同じ (%s)' % MD5_ORIG)
rom = build(os.path.join(HERE, 'source'), 'GIT_REV=v1.0.0J')   # バージョンの 表示は 元の v1.0.0 に 日本語版の J
open(OUT, 'wb').write(rom)
print('日本語版 %s  md5 %s' % (OUT, md5(rom)))
assert md5(rom) == MD5_JA, '日本語版の md5 が ちがう'
