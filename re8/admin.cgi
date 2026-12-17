#!/usr/bin/python3
# 8BIT-HUB (8bit-hub.satoru.net) の 同意 管理 (2026-12-09)。/admin/api で 呼ばれる (nginx が id/pw を 確かめて から 来る)
#   GET  … 台帳 (data/catalog.json) と 同意の 記録 (data/consent.json) を 返す
#   POST … 1 本の 同意の 記録を 書きかえ、公開する ファイルを pub/ に 作り直す
# 公開するのは 同意が「ok」の ゲームだけ。nginx は /roms/・/thumb/・/card/ を まず pub/ から 探し、なければ id/pw を 求める
# コマンドで 作り直す とき: python3 admin.cgi --publish (root で 走らせたら chown -R nginx: pub data を 忘れずに)
import fcntl, hashlib, importlib.machinery, json, os, re, sys, time
from pathlib import Path

L = Path(__file__).resolve().parent
DATA, PUB = L / 'data', L / 'pub'
STATUS = {'none': 'まだ', 'asked': '連絡した', 'ok': '同意', 'no': 'ことわられた', 'noreply': '返事なし'}
FIELDS = {'asked': 10, 'answered': 10, 'contact': 300, 'proof': 500, 'memo': 2000}


def jread(p, d):
    try:
        return json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return d


def jwrite(p, v):
    t = p.with_name(p.name + '.tmp')
    t.write_text(json.dumps(v, ensure_ascii=False, indent=1), encoding='utf-8')
    os.replace(t, p)


CREDITS = """8BIT-HUB (8bit-hub.satoru.net) - Credits / クレジット

Emulator: JSNES (Apache License 2.0) https://github.com/bfirsh/jsnes
Singing voice / 歌声: つくよみちゃんUTAU音源 (CV.夢前黎) https://tyc.rei-yumesaki.net/
Speech voice / 読み上げの 声: VOICEVOX:ずんだもん https://voicevox.hiroshiba.jp/
Live2D: ずんだもん (illustration / イラスト: 坂本アヒル, modeling / モデリング: Live2D Inc.)
Kana font for the Japanese versions / 日本語版の かなの 字形: 美咲フォント・美咲ゴシック第2 (門真なむ)

The OS, compiler and samples were written for this site.
No programs, graphics or sound from console makers are included.
OS・コンパイラ・サンプルは この サイトで 書いた もの。ゲーム機メーカーの プログラム・絵・音は 入って いません。

Singing, speech, Zundamon, touch and saving are virtual parts of this site, attached to unused addresses of the console (same idea as BASIC-HUB).
うた・読み上げ・ずんだもん・タッチ・保存は、ゲーム機の あいて いる 番地に つないだ この サイトの 仮想の 部品です (BASIC-HUB と 同じ 考え方)。
Images opened with "Open cartridge image" in the ≡ menu stay on the page and are not sent to the server.
≡ の「カセットの 絵を 開く」で 選んだ 絵は 画面の 中だけで 動き、サーバーには 送りません。

"Samples" were made on this site (source included). Other games are distributed by their authors under licenses that allow redistribution (MIT, GPL, etc.), and are listed only with their authors' permission. ROMs are unchanged unless noted; "Japanese ver." games and mods are unofficial versions made on this site with the author's permission.
「サンプル」は この サイトで 作った もの (ソースも 置いて います)。ほかの 公開ゲームは 作者が 再配布を 認めた ライセンス (MIT・GPL など) の もので、作者の 許可を もらって のせて います。ことわりが ない かぎり ROM は そのまま です。「日本語版」と 改造版は、作者の 許可を もらって この サイトで 作った 非公式の 版です。

The copyright of each game belongs to its author.
各ゲームの 著作権は、それぞれの ゲームの 作者に あります。
Each game's author, license and source are shown under the game's "How to play" on the site.
ゲームごとの 作者・ライセンス・ソースは、サイトの 各ゲームの 遊び方の 下に 出して います。

Thank you to all the authors who share their games. / ゲームを 公開して くださって いる 作者の みなさんに 感謝します。
"""


def publish(cat, con):
    # 自作の サンプル (own) は 同意が いらないので いつも 公開。
    # data/settings.json の show_all が true の あいだは、同意の 記録に かかわらず 全部 公開する (2026-12-09 持ち主の 指示「いったん ぜんぶ 出して」)。
    # そのときは どの ゲームも ライセンスの 決まりどおり 作者名と ライセンスを クレジットに 出す
    show_all = bool(jread(DATA / 'settings.json', {}).get('show_all'))
    agreed = lambda g: con.get(g['id'], {}).get('status') == 'ok' and not con.get(g['id'], {}).get('hold')
    ok = [g for g in cat['games'] if not g.get('unlisted') and (g.get('own') or show_all or agreed(g))]
    # unlisted: 一覧には 出さず、リンク (/run/ID) を 知って いる 人だけ 遊べる (持ち主の 指示 2026-12-09)。同意が あっても 一覧には 出さない
    ok += [dict(g, html=g['html'].replace('<button ', '<button data-unlisted="1" ', 1)) for g in cat['games'] if g.get('unlisted')]
    want = set(f for g in ok for f in g['files'])
    want |= {'thumb/' + f for f in os.listdir(L / 'thumb') if f.startswith('s_')}
    PUB.mkdir(exist_ok=True)
    # 絵の 住所に 中身の 番号 (?v=) を つける。Cloudflare と ブラウザが 古い 絵を おぼえて いても、かえたら すぐ 新しく なる (2026-12-12)
    def ver(m):
        f = L / m.group(1)
        return f'src="{m.group(1)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}"' if f.is_file() else m.group(0)
    pic = lambda h: re.sub(r'src="((?:roms/ja/)?thumb/[^"?]+\.png)"', ver, h)
    jwrite(PUB / 'list.json', {'html': pic(''.join(g['html'] for g in ok)), 'howto': {g['id']: g['howto'] for g in ok}})
    # CREDITS.txt は サイト 全体の 謝辞 だけ (2026-12-09、持ち主の 指示)。ゲームごとの 作者・ライセンスは 各ゲームの 説明 (howto の by・lic・cr・src) に 出す
    txt = CREDITS
    (PUB / 'roms').mkdir(exist_ok=True)
    t = PUB / 'roms' / 'CREDITS.txt.tmp'
    t.write_text(txt, encoding='utf-8')
    os.replace(t, PUB / 'roms' / 'CREDITS.txt')
    for f in want:
        p, src = PUB / f, str(L / f)
        p.parent.mkdir(parents=True, exist_ok=True)
        if p.is_symlink() and os.readlink(p) == src:
            continue
        if p.is_symlink() or p.exists():
            p.unlink()
        p.symlink_to(src)
    for root, dirs, files in os.walk(PUB, topdown=False):
        for n in files:
            p = Path(root) / n
            if p.is_symlink() and str(p.relative_to(PUB)) not in want:
                p.unlink()
        if root != str(PUB) and not os.listdir(root):
            os.rmdir(root)
    return len(ok)


def uposts():
    import sqlite3
    if not (DATA / 'hub8.sqlite').exists():
        return []
    con = sqlite3.connect(DATA / 'hub8.sqlite', timeout=10); con.row_factory = sqlite3.Row
    return [dict(r) for r in con.execute('SELECT p.slug, p.title, p.source_public, p.license, p.created, p.updated, u.name FROM posts p JOIN users u ON u.uid=p.uid WHERE p.deleted=0 ORDER BY p.created DESC LIMIT 500')]


def send(v, status='200 OK'):
    b = json.dumps(v, ensure_ascii=False).encode()
    sys.stdout.buffer.write(f'Status: {status}\r\nContent-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\n'
                            f'Content-Length: {len(b)}\r\n\r\n'.encode() + b)


def main():
    if '--publish' in sys.argv:
        print(publish(jread(DATA / 'catalog.json', {'games': []}), jread(DATA / 'consent.json', {})), '本 公開')
        return
    m = os.environ.get('REQUEST_METHOD', 'GET')
    # 見るだけの id (a など、emu では ない 人。2026-12-13): 台帳の ゲームだけ 返す。同意の 記録・投稿・書きこみは なし
    if os.environ.get('REMOTE_USER') != 'emu':
        if m != 'GET' or os.environ.get('QUERY_STRING'):
            return send({'error': 'forbidden'}, '403 Forbidden')
        return send({'catalog': {'games': jread(DATA / 'catalog.json', {'games': []})['games']}})
    if m == 'GET' and 'uposts' in os.environ.get('QUERY_STRING', ''):   # みんなの ゲーム (hub.cgi の 投稿) の 一覧
        return send({'posts': uposts()})
    if m == 'GET':
        return send({'catalog': jread(DATA / 'catalog.json', {'games': []}), 'consent': jread(DATA / 'consent.json', {}), 'status': STATUS, 'show_all': bool(jread(DATA / 'settings.json', {}).get('show_all'))})
    # ほかの サイトから 送らせない (id/pw は ブラウザが 自動で つけるので): 自前の ヘッダーと JSON を 求める
    if m != 'POST' or os.environ.get('HTTP_X_REQ') != '1' or not os.environ.get('CONTENT_TYPE', '').startswith('application/json'):
        return send({'error': 'bad request'}, '400 Bad Request')
    try:
        n = int(os.environ.get('CONTENT_LENGTH') or 0)
        req = json.loads(sys.stdin.buffer.read(min(n, 20000)).decode())
    except Exception:
        return send({'error': 'bad json'}, '400 Bad Request')
    if 'udel' in req:   # みんなの ゲームを 管理する 人が 消す
        import sqlite3
        con = sqlite3.connect(DATA / 'hub8.sqlite', timeout=10); con.row_factory = sqlite3.Row
        r = con.execute('SELECT * FROM posts WHERE slug=? AND deleted=0', (str(req['udel'])[:10],)).fetchone()
        if not r:
            return send({'error': 'no such post'}, '404 Not Found')
        sys.path.insert(0, str(L)); import importlib.util
        spec = importlib.util.spec_from_file_location('hub8', str(L / 'hub.cgi'), loader=importlib.machinery.SourceFileLoader('hub8', str(L / 'hub.cgi')))
        h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h); h.delete_post(con, r)
        with open(DATA / 'log.txt', 'a', encoding='utf-8') as f:
            f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M'), 'udel': r['slug'], 'title': r['title']}, ensure_ascii=False) + '\n')
        return send({'ok': True})
    with open(DATA / '.lock', 'w') as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        if 'show_all' in req:   # 全部 出す・同意の ものだけ の 切りかえ
            st = jread(DATA / 'settings.json', {}); st['show_all'] = bool(req['show_all']); jwrite(DATA / 'settings.json', st)
            with open(DATA / 'log.txt', 'a', encoding='utf-8') as f:
                f.write(json.dumps({'t': time.strftime('%Y-%m-%d %H:%M'), 'show_all': st['show_all']}) + '\n')
            n = publish(jread(DATA / 'catalog.json', {'games': []}), jread(DATA / 'consent.json', {}))
            return send({'ok': True, 'show_all': st['show_all'], 'public': n})
        cat = jread(DATA / 'catalog.json', {'games': []})
        con = jread(DATA / 'consent.json', {})
        gid = str(req.get('id', ''))
        if gid not in {g['id'] for g in cat['games']}:
            return send({'error': 'no such game'}, '404 Not Found')
        st = req.get('status')
        if st not in STATUS:
            return send({'error': 'bad status'}, '400 Bad Request')
        rec = {'status': st}
        for k, mx in FIELDS.items():
            v = str(req.get(k, '') or '')[:mx]
            if k in ('asked', 'answered') and v and not re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
                return send({'error': 'bad date: ' + k}, '400 Bad Request')
            rec[k] = v
        old = con.get(gid, {})
        rec['updated'] = time.strftime('%Y-%m-%d %H:%M')
        con[gid] = rec
        jwrite(DATA / 'consent.json', con)
        with open(DATA / 'log.txt', 'a', encoding='utf-8') as f:
            f.write(json.dumps({'t': rec['updated'], 'id': gid, 'from': old.get('status', 'none'), **rec}, ensure_ascii=False) + '\n')
        n = publish(cat, con)
    send({'ok': True, 'record': rec, 'public': n})


main()
