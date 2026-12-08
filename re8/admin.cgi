#!/usr/bin/python3
# RE-8 (emu.satoru.net) の 同意 管理 (2026-12-09)。/admin/api で 呼ばれる (nginx が id/pw を 確かめて から 来る)
#   GET  … 台帳 (data/catalog.json) と 同意の 記録 (data/consent.json) を 返す
#   POST … 1 本の 同意の 記録を 書きかえ、公開する ファイルを pub/ に 作り直す
# 公開するのは 同意が「ok」の ゲームだけ。nginx は /roms/・/thumb/・/card/ を まず pub/ から 探し、なければ id/pw を 求める
# コマンドで 作り直す とき: python3 admin.cgi --publish (root で 走らせたら chown -R nginx: pub data を 忘れずに)
import fcntl, json, os, re, sys, time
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


def publish(cat, con):
    # 自作の サンプル (own) は 同意が いらないので いつも 公開。
    # data/settings.json の show_all が true の あいだは、同意の 記録に かかわらず 全部 公開する (2026-12-09 持ち主の 指示「いったん ぜんぶ 出して」)。
    # そのときは どの ゲームも ライセンスの 決まりどおり 作者名と ライセンスを クレジットに 出す
    show_all = bool(jread(DATA / 'settings.json', {}).get('show_all'))
    agreed = lambda g: con.get(g['id'], {}).get('status') == 'ok'
    ok = [g for g in cat['games'] if g.get('own') or show_all or agreed(g)]
    want = set(f for g in ok for f in g['files'])
    want |= {'thumb/' + f for f in os.listdir(L / 'thumb') if f.startswith('s_')}
    PUB.mkdir(exist_ok=True)
    jwrite(PUB / 'list.json', {'html': ''.join(g['html'] for g in ok), 'howto': {g['id']: g['howto'] for g in ok}})
    a = [g['credit'] for g in ok if not g['ja'] and not g.get('own')]
    o = [g['credit'] for g in ok if g.get('own')]
    b = [g['credit'] for g in ok if g['ja']]
    head = ('RE-8 の 実験ページに 置いて いる 公開ゲーム (作者が オープンソースや 自由に 配れる ライセンスで 配った ROM を そのまま 置いた もの)' if show_all else
            'RE-8 の 実験ページに 置いて いる 公開ゲーム (どれも 作者の 同意を 得て、作者が 配った ROM を そのまま 置いた もの)')
    txt = head + '\n\n' + ('\n'.join(a) if a else '(いまは 同意を いただいて いる ところです)') + '\n'
    if o:
        txt += '\nこの サイトで 作った サンプル (同意は いらない もの)\n' + '\n'.join(o) + '\n'
    if b:
        txt += ('\nこの サイトで 日本語に した 版 (非公式。元の ライセンスに したがう)\n' if show_all else '\nこの サイトで 日本語に した 版 (元の 作者の 同意を 得た もの)\n') + '\n'.join(b) + '\n'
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


def send(v, status='200 OK'):
    b = json.dumps(v, ensure_ascii=False).encode()
    sys.stdout.buffer.write(f'Status: {status}\r\nContent-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\n'
                            f'Content-Length: {len(b)}\r\n\r\n'.encode() + b)


def main():
    if '--publish' in sys.argv:
        print(publish(jread(DATA / 'catalog.json', {'games': []}), jread(DATA / 'consent.json', {})), '本 公開')
        return
    m = os.environ.get('REQUEST_METHOD', 'GET')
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
