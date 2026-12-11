#!/usr/bin/python3
# 8BIT-HUB の ログインと 投稿 (2026-12-10)。データは data/hub8.sqlite (nginx は /data/ を 出さない)
# ログインは BASIC-HUB の ID を つかう (SSO)。BASIC-HUB の Cookie (hub_s) には さわらない:
#   /auth/login?back=/…  … ランダムな state を Cookie h8_st (Path=/auth、10 分) に 入れて、BASIC-HUB の a=sso へ
#   /auth?code&state     … state が Cookie と 同じか 見て、コードを サーバーの 中で BASIC-HUB に わたして (api.cgi を
#                          HUB_SSO_LOCAL=1 で 直接 動かす。インターネットを 通らない) {uid, name, display, icon} を もらい、
#                          この サイトだけの セッション (Cookie h8_s、HttpOnly Secure SameSite=Lax) を 作る
# API は /hub?a=…   GET me / list (user, offset) / get id / rom id / src id (ダウンロード) / user name / quota
#                   POST (JSON、Origin を 確かめる) post / update / delete / logout
# ページ: /p/<slug> (作品。OGP つきの index.html) と /u/<name> (人の 作品)
# ソース 非公開の 作品は、ROM だけ 出す。プログラム (JS) は 作者 本人にしか 返さない
import base64, hashlib, hmac, html, io, json, os, re, secrets, sqlite3, struct, subprocess, sys, time, urllib.parse, zlib
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / 'data'
DB = DATA / 'hub8.sqlite'
THUMB = DATA / 'uthumb'   # 投稿の 画面の 絵 (nginx が /uthumb/ で 出す。CGI が 書ける のは data/ と pub/ だけ)
SITE = 'https://8bit-hub.satoru.net'
HUB = 'https://basic-hub.satoru.net'
HUB_API = '/var/www/sites/basic-hub.satoru.net/api.cgi'
SESSION_DAYS = 90
MAX_CODE = 64000
POST_INTERVAL, POST_PER_HOUR, POST_PER_DAY, POST_TOTAL, IP_POST_PER_DAY = 30, 10, 30, 200, 60
UPDATE_INTERVAL, UPDATE_PER_DAY = 5, 100
BUILD_PER_HOUR = 60            # 変換 (失敗も 数える) の 1 時間の 回数
PROFILE_TTL = 6 * 3600         # BASIC-HUB の 表示名・アイコンを 取りなおす 間かく
GENRES = {0: 'アクション', 1: 'アクション', 2: 'パズル・ボード', 3: '探検・RPG', 4: 'スポーツ・対戦', 5: 'アクション', 6: '音楽・歌', 7: 'パズル・ボード'}   # 2026-12-10 に 5 つに まとめた (1・5・7 は 前の 値)
LICENSES = {'MIT': 'MIT', 'CC0-1.0': 'CC0', 'CC-BY-4.0': 'CC BY 4.0', 'CC-BY-SA-4.0': 'CC BY-SA 4.0'}
SHARE_ALIKE = {'CC-BY-SA-4.0'}   # 改造した 作品も 同じ ライセンスで ソース 公開
cookies_out = []


def secret(name):
    p = DATA / name
    if not p.exists():
        p.write_text(secrets.token_urlsafe(32))
        p.chmod(0o600)
    return p.read_text().strip()


def send(body, status='200 OK', ctype='application/json; charset=utf-8', extra=''):
    if isinstance(body, str):
        body = body.encode()
    head = f'Status: {status}\r\nContent-Type: {ctype}\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: strict-origin-when-cross-origin\r\n' + extra
    if 'Cache-Control' not in extra:
        head += 'Cache-Control: no-store\r\n'
    for c in cookies_out:
        head += f'Set-Cookie: {c}\r\n'
    sys.stdout.buffer.write((head + f'Content-Length: {len(body)}\r\n\r\n').encode() + body)
    sys.exit(0)


def out(obj, status='200 OK'):
    send(json.dumps(obj, ensure_ascii=False), status)


def fail(msg, status='400 Bad Request', **kw):
    out(dict(error=msg, **kw), status)


def redirect(url):
    send(b'', '303 See Other', 'text/plain', f'Location: {url}\r\nReferrer-Policy: no-referrer\r\n')


def db():
    con = sqlite3.connect(DB, timeout=10)
    con.row_factory = sqlite3.Row
    con.executescript('''
      PRAGMA journal_mode=WAL;
      CREATE TABLE IF NOT EXISTS users(uid INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE, display TEXT NOT NULL DEFAULT '',
        icon TEXT NOT NULL DEFAULT '', created INTEGER NOT NULL, refreshed INTEGER NOT NULL DEFAULT 0);
      CREATE TABLE IF NOT EXISTS sessions(th TEXT PRIMARY KEY, uid INTEGER NOT NULL, created INTEGER NOT NULL, expires INTEGER NOT NULL);
      CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY, slug TEXT UNIQUE, uid INTEGER NOT NULL, title TEXT NOT NULL,
        about TEXT NOT NULL DEFAULT '', genre INTEGER NOT NULL DEFAULT 0, code TEXT NOT NULL, rom BLOB NOT NULL, bytes INTEGER NOT NULL DEFAULT 0,
        source_public INTEGER NOT NULL DEFAULT 1, license TEXT NOT NULL DEFAULT 'MIT', from_id INTEGER, version INTEGER NOT NULL DEFAULT 1,
        created INTEGER NOT NULL, updated INTEGER NOT NULL, deleted INTEGER NOT NULL DEFAULT 0, iphash TEXT NOT NULL DEFAULT '');
      CREATE INDEX IF NOT EXISTS posts_list ON posts(deleted, created);
      CREATE INDEX IF NOT EXISTS posts_uid ON posts(uid, deleted);
      CREATE TABLE IF NOT EXISTS versions(post_id INTEGER, n INTEGER, code TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(post_id, n));
      CREATE TABLE IF NOT EXISTS edits(uid INTEGER, t INTEGER);
      CREATE TABLE IF NOT EXISTS builds(uid INTEGER, t INTEGER);
      CREATE TABLE IF NOT EXISTS favs(uid INTEGER NOT NULL, k TEXT NOT NULL, created INTEGER NOT NULL, PRIMARY KEY(uid, k));
      CREATE TABLE IF NOT EXISTS mcp_keys(th TEXT PRIMARY KEY, uid INTEGER NOT NULL, created INTEGER NOT NULL, used INTEGER NOT NULL DEFAULT 0, pub INTEGER NOT NULL DEFAULT 0);''')
    # 2026-12-11: ai = 作った AI の 名前 ('' は 人)。listed = 1 公開 / 0 ストック (自分だけ 見える)。project = エディタの データ (エディタで 作った とき)
    cols = {r[1] for r in con.execute('PRAGMA table_info(posts)')}
    for c, d in (('ai', "TEXT NOT NULL DEFAULT ''"), ('listed', 'INTEGER NOT NULL DEFAULT 1'), ('project', 'TEXT')):
        if c not in cols:
            con.execute(f'ALTER TABLE posts ADD COLUMN {c} {d}')
    return con


def iphash():
    ip = os.environ.get('REMOTE_ADDR', '')
    return hmac.new(secret('hub8.salt').encode(), ip.encode(), 'sha256').hexdigest()[:32]


def clean_text(s, limit, name, multiline=False):
    s = (s or '').replace('\r\n', '\n').replace('\r', '\n')
    s = re.sub(r'[\x00-\x08\x0b-\x1f\x7f‪-‮⁦-⁩]', '', s if multiline else s.replace('\n', ' ')).strip()
    if multiline:
        s = re.sub(r'\n{3,}', '\n\n', s)
    if len(s) > limit:
        fail(f'{name}は {limit} 文字までです')
    return s


# ── BASIC-HUB との つなぎ (同じ 機械の 中で api.cgi を 直接 動かす) ──
def hub_call(query):
    env = {'REQUEST_METHOD': 'GET', 'QUERY_STRING': urllib.parse.urlencode(query), 'REMOTE_ADDR': '127.0.0.1',
           'PATH': '/usr/bin:/bin', 'HUB_SSO_LOCAL': '1' if query.get('a') == 'sso_redeem' else ''}
    try:
        r = subprocess.run(['/usr/bin/python3', HUB_API], env=env, capture_output=True, timeout=15, stdin=subprocess.DEVNULL)
        head, _, body = r.stdout.partition(b'\r\n\r\n')
        st = int(re.match(rb'Status: (\d+)', head).group(1))
        return st, json.loads(body.decode())
    except Exception:
        return 0, {}


def hub_post(body):
    """ログイン・登録を BASIC-HUB に たのむ (POST、サーバーの 中だけ)。失敗の 回数は 本当の 相手の IP で 数える"""
    raw = json.dumps(body).encode()
    env = {'REQUEST_METHOD': 'POST', 'QUERY_STRING': 'a=' + body['a'], 'CONTENT_TYPE': 'application/json', 'CONTENT_LENGTH': str(len(raw)),
           'REMOTE_ADDR': os.environ.get('REMOTE_ADDR', ''), 'PATH': '/usr/bin:/bin', 'HUB_SSO_LOCAL': '1'}
    try:
        r = subprocess.run(['/usr/bin/python3', HUB_API], env=env, input=raw, capture_output=True, timeout=20)
        head, _, b = r.stdout.partition(b'\r\n\r\n')
        return int(re.match(rb'Status: (\d+)', head).group(1)), json.loads(b.decode())
    except Exception:
        return 0, {}


def start_session(con, d, now):
    with con:
        keep_user(con, int(d['uid']), d['user'], now)
        tok = secrets.token_urlsafe(32)
        con.execute('INSERT INTO sessions VALUES(?,?,?,?)', (hashlib.sha256(tok.encode()).hexdigest(), int(d['uid']), now, now + SESSION_DAYS * 86400))
        con.execute('DELETE FROM sessions WHERE expires<?', (now,))
    cookie('h8_s', tok, SESSION_DAYS * 86400)


def keep_user(con, uid, u, now):
    con.execute('INSERT INTO users(uid, name, display, icon, created, refreshed) VALUES(?,?,?,?,?,?) '
                'ON CONFLICT(uid) DO UPDATE SET name=excluded.name, display=excluded.display, icon=excluded.icon, refreshed=excluded.refreshed',
                (uid, u['name'], (u.get('display') or '')[:30], u.get('icon') if re.fullmatch(r'[0-9a-f]{256}', u.get('icon') or '') else '', now, now))


def refresh(con, row, now, ttl=PROFILE_TTL):
    """BASIC-HUB で かえた 表示名・アイコンを 取りこむ (公開の プロフィールを 読むだけ)"""
    if row and now - row['refreshed'] > ttl:
        st, d = hub_call({'a': 'user', 'name': row['name']})
        with con:
            if st == 200 and d.get('name') == row['name']:
                keep_user(con, row['uid'], d, now)
            else:
                con.execute('UPDATE users SET refreshed=? WHERE uid=?', (now, row['uid']))
        return con.execute('SELECT * FROM users WHERE uid=?', (row['uid'],)).fetchone()
    return row


def cookie(name, val, age, path='/'):
    cookies_out.append(f'{name}={val}; Path={path}; Max-Age={age}; HttpOnly; Secure; SameSite=Lax')


def get_cookie(name):
    m = re.search(r'(?:^|;\s*)' + name + r'=([A-Za-z0-9_.~-]{16,400})', os.environ.get('HTTP_COOKIE', ''))
    return m.group(1) if m else None


def me(con):
    t = get_cookie('h8_s')
    if not t:
        return None
    return con.execute('SELECT u.* FROM sessions s JOIN users u ON u.uid=s.uid WHERE s.th=? AND s.expires>?',
                       (hashlib.sha256(t.encode()).hexdigest(), int(time.time()))).fetchone()


def pub_user(u):
    return {'name': u['name'], 'display': u['display'] or u['name'], 'icon': u['icon']}


def need(con):
    u = me(con)
    if not u:
        fail('ログイン して ください', '401 Unauthorized', code='login')
    return u


def too_many(msg, wait):
    out({'error': msg, 'code': 'limit', 'retry_after': max(1, int(wait))}, f'429 Too Many Requests\r\nRetry-After: {max(1, int(wait))}')


def safe_back(b):
    b = b or '/'
    return b if re.fullmatch(r"/(?![/\\])[A-Za-z0-9_.~%/#?=&+-]{0,200}", b) else '/'


# ── ログイン ──
def auth_login(q):
    st = secrets.token_urlsafe(24)
    back = base64.urlsafe_b64encode(safe_back(q.get('back')).encode()).decode().rstrip('=')
    cookie('h8_st', f'{st}.{back}', 600, '/auth')
    redirect(f'{HUB}/api.cgi?' + urllib.parse.urlencode({'a': 'sso', 'to': '8bit', 'state': st, **({'new': '1'} if q.get('new') == '1' else {})}))


def auth_page(q):
    # 2026-12-10 から ログインは 8BIT-HUB の 画面 (login.html) で する。BASIC-HUB には 行かない
    redirect(SITE + '/login.html?' + urllib.parse.urlencode({'back': safe_back(q.get('back')), **({'new': '1'} if q.get('new') == '1' else {})}))


def err_page(msg_ja, msg_en):
    e = html.escape
    send(f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>8BIT-HUB</title><style>body{{font:16px/1.7 system-ui,sans-serif;background:#ece5d3;color:#2b2520;margin:0;padding:40px 20px;text-align:center}}a{{display:inline-block;margin:8px;padding:8px 16px;border-radius:6px;background:#8c1d1d;color:#f4eedd;text-decoration:none;font-weight:700}}</style></head>
<body><p>{e(msg_ja)}<br><small>{e(msg_en)}</small></p><p><a href="/auth/login">もう いちど ログイン / Log in again</a> <a href="/">8BIT-HUB へ / Back</a></p></body></html>''',
         '400 Bad Request', 'text/html; charset=utf-8')


def auth_back(con, q, now):
    c = get_cookie('h8_st') or ''
    st, _, back = c.partition('.')
    cookies_out.append('h8_st=; Path=/auth; Max-Age=0; HttpOnly; Secure; SameSite=Lax')
    if not st or not q.get('code') or not hmac.compare_digest(st, q.get('state') or ''):
        err_page('ログインの 確かめが できませんでした。もう いちど ためして ください。', 'Login could not be verified. Please try again.')
    s, d = hub_call({'a': 'sso_redeem', 'code': q['code'][:100], 'to': '8bit', 'state': st})
    if s != 200 or not d.get('uid') or not d.get('user'):
        err_page('ログインの 期限が 切れました。もう いちど ためして ください。', 'The login expired. Please try again.')
    with con:
        keep_user(con, int(d['uid']), d['user'], now)
        tok = secrets.token_urlsafe(32)
        con.execute('INSERT INTO sessions VALUES(?,?,?,?)', (hashlib.sha256(tok.encode()).hexdigest(), int(d['uid']), now, now + SESSION_DAYS * 86400))
        con.execute('DELETE FROM sessions WHERE expires<?', (now,))
    cookie('h8_s', tok, SESSION_DAYS * 86400)
    try:
        b = base64.urlsafe_b64decode(back + '=' * (-len(back) % 4)).decode()
    except Exception:
        b = '/'
    redirect(SITE + safe_back(b))


# ── 作品 ──
def set_slug(con, pid):
    salt = secret('hub8.slug.key')
    for k in range(100):
        sl = hashlib.md5(f'{salt}:{pid}:{k}'.encode()).hexdigest()[:10]
        if not con.execute('SELECT 1 FROM posts WHERE slug=?', (sl,)).fetchone():
            con.execute('UPDATE posts SET slug=? WHERE id=?', (sl, pid))
            return sl
    raise RuntimeError('slug')


POST_SQL = 'SELECT p.*, u.name AS name, u.display AS display, u.icon AS icon FROM posts p JOIN users u ON u.uid=p.uid'


def thumb_ver(slug):
    try:
        return int((THUMB / f'{slug}.png').stat().st_mtime)
    except OSError:
        return 0


def summary(r):
    return {'id': r['slug'], 'title': r['title'], 'genre': r['genre'], 'name': r['name'], 'display': r['display'] or r['name'], 'icon': r['icon'],
            'source_public': bool(r['source_public']), 'license': r['license'] if r['source_public'] else '', 'created': r['created'], 'updated': r['updated'],
            'version': r['version'], 'bytes': r['bytes'], 'thumb': thumb_ver(r['slug']), 'desc': ' '.join((r['about'] or '').split())[:90],
            'ai': r['ai'] or '', 'listed': bool(r['listed']), 'editor': bool(r['project'])}


def post_of(con, slug):
    if not re.fullmatch(r'[0-9a-f]{10}', slug or ''):
        return None
    r = con.execute(f'{POST_SQL} WHERE p.slug=? AND p.deleted=0', (slug,)).fetchone()
    if r and not r['listed']:      # ストックは 作者 本人に だけ 見せる
        u = me(con)
        if not (u and u['uid'] == r['uid']):
            return None
    return r


def build(con, u, code, now):
    con.execute('DELETE FROM builds WHERE t<?', (now - 3600,))
    if con.execute('SELECT COUNT(*) FROM builds WHERE uid=?', (u['uid'],)).fetchone()[0] >= BUILD_PER_HOUR:
        too_many(f'変換が 多すぎます。1 時間に {BUILD_PER_HOUR} 回までです', 600)
    with con:
        con.execute('INSERT INTO builds VALUES(?,?)', (u['uid'], now))
    try:
        r = subprocess.run(['node', str(BASE / 'tools' / 'build.js')], input=code.encode(), capture_output=True, timeout=20)
        d = json.loads(r.stdout.decode())
    except Exception:
        fail('変換が うまく いきませんでした', '500 Internal Server Error')
    if not d.get('ok'):
        fail(d.get('error') or '変換できません', '422 Unprocessable Entity', code='build', line=d.get('line'))
    return base64.b64decode(d['rom']), int(d.get('bytes') or 0)


def check_code(code):
    code = (code or '').replace('\r\n', '\n').replace('\r', '\n').strip('\n')
    if not code.strip():
        fail('プログラムが 空です')
    if len(code.encode()) > MAX_CODE:
        fail('プログラムが 長すぎます (64KB まで)')
    if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', code):
        fail('プログラムに 使えない 文字が 入って います')
    return code + '\n'


def png_of(v):
    """サムネイル: data:image/png;base64,… の 256×240 の PNG だけ。PIL が あれば 読みなおして 余計な ものを 落とす"""
    m = re.fullmatch(r'data:image/png;base64,([A-Za-z0-9+/=]{100,300000})', v or '')
    if not m:
        return None
    try:
        b = base64.b64decode(m.group(1), validate=True)
    except Exception:
        return None
    if len(b) > 200000 or b[:8] != b'\x89PNG\r\n\x1a\n' or b[12:16] != b'IHDR' or struct.unpack('>II', b[16:24]) != (256, 240):
        return None
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(b)); im.load()
        if im.size != (256, 240):
            return None
        o = io.BytesIO(); im.convert('RGB').save(o, 'PNG', optimize=True)
        return o.getvalue()
    except ImportError:
        return b
    except Exception:
        return None


def save_thumb(slug, png):
    THUMB.mkdir(exist_ok=True)
    t = THUMB / f'{slug}.png.tmp'
    t.write_bytes(png)
    os.replace(t, THUMB / f'{slug}.png')
    try:   # OGP カード (1200×630): 画面を 2 倍に して 真ん中に
        from PIL import Image
        im = Image.open(io.BytesIO(png)).convert('RGB').resize((560, 525), Image.NEAREST)
        card = Image.new('RGB', (1200, 630), (140, 29, 29))
        card.paste(Image.new('RGB', (600, 565), (27, 26, 24)), (300, 32)); card.paste(im, (320, 52))
        card.save(THUMB / f'{slug}-card.png.tmp', 'PNG', optimize=True)
        os.replace(THUMB / f'{slug}-card.png.tmp', THUMB / f'{slug}-card.png')
    except Exception:
        pass


def form_body():
    n = int(os.environ.get('CONTENT_LENGTH') or 0)
    if n > 300000:
        fail('大きすぎます', '413 Payload Too Large')
    if 'application/json' not in os.environ.get('CONTENT_TYPE', ''):
        fail('JSON で 送って ください')
    try:
        d = json.loads(sys.stdin.buffer.read(n).decode('utf-8', 'replace') or '{}')
        return {k: v if isinstance(v, str) else json.dumps(v) if not isinstance(v, (bool, int)) else str(int(v)) for k, v in d.items()}
    except ValueError:
        fail('JSON が 読めません')


def same_site():
    o = os.environ.get('HTTP_ORIGIN', '')
    if o:
        return o == SITE
    return os.environ.get('HTTP_SEC_FETCH_SITE', '') == 'same-origin'


def lic_check(con, q, frm, public, lic):
    """改造: 元の ライセンスが CC BY-SA なら、同じ ライセンスで ソース 公開に する"""
    if frm and frm['license'] in SHARE_ALIKE and (not public or lic != frm['license']):
        fail('元の 作品が CC BY-SA 4.0 なので、ソースを 公開して 同じ CC BY-SA 4.0 に して ください', code='license')


def opts(q, r=None):
    public = q['public'] == '1' if q.get('public') in ('0', '1') else bool(r['source_public']) if r else True
    lic = q.get('license') if q.get('license') in LICENSES else (r['license'] if r and r['license'] in LICENSES else 'MIT')
    try:
        genre = int(q['genre']) if 'genre' in q else (r['genre'] if r else 0)
    except ValueError:
        genre = 0
    return public, lic if public else '', genre if genre in GENRES else 0


def api(con, method, q, now):
    a = q.get('a', '')
    if method == 'GET':
        if a == 'me':
            u = refresh(con, me(con), now)
            out({'user': pub_user(u) if u else None})
        if a == 'list':
            off = max(0, int(q.get('offset') or 0) if (q.get('offset') or '0').isdigit() else 0)
            lim = 60
            where, args = 'p.deleted=0', []
            m = me(con)
            if q.get('user'):
                where += ' AND u.name=?'; args.append(q['user'].lower()[:20])
            if not (m and q.get('user') and q['user'].lower()[:20] == m['name']):
                where += ' AND p.listed=1'      # ストックは 自分の ページだけ
            if q.get('ai') == '1':
                where += " AND p.ai<>''"
            if q.get('ai') == '0':
                where += " AND p.ai=''"
            rows = con.execute(f'{POST_SQL} WHERE {where} ORDER BY p.created DESC LIMIT ? OFFSET ?', (*args, lim + 1, off)).fetchall()
            out({'posts': [summary(r) for r in rows[:lim]], 'more': len(rows) > lim})
        if a == 'get':
            r = post_of(con, q.get('id'))
            if not r:
                fail('見つかりません', '404 Not Found')
            u = me(con)
            mine = bool(u and u['uid'] == r['uid'])
            d = dict(summary(r), about=r['about'], mine=mine)
            if r['source_public'] or mine:      # ソース 非公開の プログラムは 作者 本人に だけ
                d['code'] = r['code']
                if r['project']:
                    d['project'] = json.loads(r['project'])
            if r['from_id']:
                f = con.execute('SELECT p.slug, p.title, p.deleted, u.name FROM posts p JOIN users u ON u.uid=p.uid WHERE p.id=?', (r['from_id'],)).fetchone()
                if f:
                    d['from'] = {'id': f['slug'], 'title': f['title'], 'name': f['name']} if not f['deleted'] else {'deleted': True}
            d['kids'] = [{'id': k['slug'], 'title': k['title'], 'name': k['name']} for k in con.execute(
                'SELECT p.slug, p.title, u.name FROM posts p JOIN users u ON u.uid=p.uid WHERE p.from_id=? AND p.deleted=0 AND p.listed=1 ORDER BY p.id DESC LIMIT 30', (r['id'],))]
            out(d)
        if a == 'rom':
            r = con.execute('SELECT rom, updated, listed, uid FROM posts WHERE slug=? AND deleted=0', (q.get('id') or '',)).fetchone()
            if r and not r['listed']:
                m = me(con)
                r = r if m and m['uid'] == r['uid'] else None
            if not r:
                fail('見つかりません', '404 Not Found')
            send(bytes(r['rom']), ctype='application/octet-stream', extra='Cache-Control: ' + ('public, max-age=31536000, immutable' if q.get('v') == str(r['updated']) else 'no-cache') + '\r\n')
        if a == 'src':
            r = post_of(con, q.get('id'))
            u = me(con)
            if not r or not (r['source_public'] or (u and u['uid'] == r['uid'])):
                fail('見つかりません', '404 Not Found')
            lic = LICENSES.get(r['license'], 'all rights reserved') if r['source_public'] else 'source private'
            head = f"// {r['title']} - by {r['name']} - License: {lic} - {SITE}/p/{r['slug']}\n"
            send(head + r['code'], ctype='text/javascript; charset=utf-8',
                 extra=f"Content-Disposition: attachment; filename=\"re8-{r['slug']}.js\"\r\n")
        if a == 'user':
            # 人の ページ: BASIC-HUB の 公開プロフィール (ID は 共通) と、8BIT-HUB の ゲームの 数。8BIT-HUB に まだ 来て いない 人も 出す
            name = (q.get('name') or '').lower()[:20]
            st, d = hub_call({'a': 'user', 'name': name})
            if st != 200 or d.get('name') != name:
                fail('その ID の 人は いません', '404 Not Found')
            u = con.execute('SELECT * FROM users WHERE name=?', (name,)).fetchone()
            if u and (u['display'] != (d.get('display') or name) or (u['icon'] or '') != (d.get('icon') or '')):
                with con:
                    keep_user(con, u['uid'], d, now)
            m = me(con)
            n = con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND deleted=0 AND listed=1', (u['uid'],)).fetchone()[0] if u else 0
            st = con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND deleted=0 AND listed=0', (u['uid'],)).fetchone()[0] if u and m and m['uid'] == u['uid'] else 0
            out({'name': name, 'display': d.get('display') or name, 'icon': d.get('icon') or '', 'bio': (d.get('bio') or '')[:500],
                 'joined': int(d.get('created') or 0), 'basic_posts': int(d.get('posts') or 0), 'posts': n,
                 'me': bool(m and u and m['uid'] == u['uid']), 'stock': st, 'hub': f"{HUB}/u/{name}/" if d.get('posts') else ''})   # BASIC-HUB で 作品を 出して いない 人には BASIC-HUB を 出さない
        if a == 'favs':      # お気に入り (自分だけ 見える)
            u = need(con)
            out({'favs': [r[0] for r in con.execute('SELECT k FROM favs WHERE uid=? ORDER BY created DESC', (u['uid'],))]})
        if a == 'mcpkey':
            u = need(con)
            r = con.execute('SELECT created, used, pub FROM mcp_keys WHERE uid=?', (u['uid'],)).fetchone()
            out({'has': bool(r), 'created': r['created'] if r else 0, 'used': r['used'] if r else 0, 'pub': bool(r and r['pub'])})
        if a == 'quota':
            u = need(con)
            c = lambda sec: con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND created>?', (u['uid'], now - sec)).fetchone()[0]
            out({'post_hour': {'used': c(3600), 'max': POST_PER_HOUR}, 'post_day': {'used': c(86400), 'max': POST_PER_DAY}})
        fail('使い方が ちがいます', '405 Method Not Allowed')

    # ── 書く (POST だけ。ほかの サイトからは 送らせない) ──
    if method != 'POST' or not same_site():
        fail('ほかの サイトからは 送れません', '403 Forbidden')
    q.update(form_body())
    a = q.get('a', '')
    # 8BIT-HUB の 画面で ログイン・登録 (2026-12-10): ID は BASIC-HUB と 共通。確かめは BASIC-HUB の api.cgi が する。BASIC-HUB の ログインとは 別
    if a in ('login', 'register'):
        body = {'a': 'local_' + a, 'name': str(q.get('name') or '')[:40], 'password': str(q.get('password') or '')[:200]}
        if a == 'register':
            body.update(display=str(q.get('display') or '')[:60], website=str(q.get('website') or '')[:10])
        st, d = hub_post(body)
        if st != 200 or not d.get('uid') or not d.get('user'):
            out({'error': d.get('error') or 'ログイン できませんでした'}, f'{st or 502} Error')
        start_session(con, d, now)
        out({'user': {'name': d['user']['name'], 'display': d['user'].get('display') or d['user']['name'], 'icon': d['user'].get('icon') or ''}})
    if a == 'fav':
        # お気に入りの ★: k は 公開ゲームの ID (re8_snake など) か p:作品ID。on=1 で つける、0 で 外す。keys=[…] で まとめて つける (ログイン前の ★ を 引きつぐ)
        u = need(con)
        try:
            ks = json.loads(q['keys']) if q.get('keys') else [q.get('k')]
        except ValueError:
            ks = []
        ks = ks if isinstance(ks, list) else []
        ks = [str(k) for k in ks[:500] if isinstance(k, str) and re.fullmatch(r'(?:p:[0-9a-f]{10}|[A-Za-z0-9_.-]{1,40})', k)]
        on = str(q.get('on', '1')) not in ('0', 'false', '')
        with con:
            for k in ks:
                if on:
                    con.execute('INSERT OR IGNORE INTO favs VALUES(?,?,?)', (u['uid'], k, now))
                else:
                    con.execute('DELETE FROM favs WHERE uid=? AND k=?', (u['uid'], k))
            n = con.execute('SELECT COUNT(*) FROM favs WHERE uid=?', (u['uid'],)).fetchone()[0]
            if n > 2000:
                con.execute('DELETE FROM favs WHERE uid=? AND k IN (SELECT k FROM favs WHERE uid=? ORDER BY created LIMIT ?)', (u['uid'], u['uid'], n - 2000))
        out({'ok': True})
    if a == 'logout':
        t = get_cookie('h8_s')
        if t:
            with con:
                con.execute('DELETE FROM sessions WHERE th=?', (hashlib.sha256(t.encode()).hexdigest(),))
        cookie('h8_s', '', 0)
        out({'ok': True})
    u = need(con)
    ih = iphash()
    if a == 'post':
        title = clean_text(q.get('title'), 60, '題名')
        if not title:
            fail('題名を 入れて ください')
        about = clean_text(q.get('about'), 1000, '説明', multiline=True)
        if len(re.findall(r'https?://', about)) > 3:
            fail('説明の リンクは 3 つまでです')
        public, lic, genre = opts(q)
        frm = None
        if q.get('from'):
            frm = post_of(con, q['from'])
            if frm and not frm['source_public']:
                frm = None
        lic_check(con, q, frm, public, lic)
        png = png_of(q.get('thumb'))
        if not png:
            fail('画面の 絵 (サムネイル) が 正しく ありません。▶ 実行 して から 投稿 して ください')
        code = check_code(q.get('code'))
        last = con.execute('SELECT MAX(created) FROM posts WHERE uid=?', (u['uid'],)).fetchone()[0] or 0
        if now - last < POST_INTERVAL:
            too_many(f'続けて 投稿する ときは {POST_INTERVAL} 秒 あけて ください', last + POST_INTERVAL - now)
        for sec, most, name in ((3600, POST_PER_HOUR, '1 時間'), (86400, POST_PER_DAY, '1 日')):
            n, first = con.execute('SELECT COUNT(*), MIN(created) FROM posts WHERE uid=? AND created>?', (u['uid'], now - sec)).fetchone()
            if n >= most:
                too_many(f'投稿が 多すぎます。{name}に {most} 本までです', first + sec - now)
        if con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND deleted=0', (u['uid'],)).fetchone()[0] >= POST_TOTAL:
            fail(f'置けるのは {POST_TOTAL} 本までです。いらない ものを 消して ください', '403 Forbidden')
        n, first = con.execute('SELECT COUNT(*), MIN(created) FROM posts WHERE iphash=? AND created>?', (ih, now - 86400)).fetchone()
        if n >= IP_POST_PER_DAY:
            too_many('この 回線からの 投稿が 多すぎます。あした また 投稿 して ください', first + 86400 - now)
        rom, nb = build(con, u, code, now)
        con.execute('BEGIN IMMEDIATE')
        listed = 0 if q.get('listed') == '0' else 1      # 0 は ストック (自分だけ 見える)
        cur = con.execute('INSERT INTO posts(uid,title,about,genre,code,rom,bytes,source_public,license,from_id,created,updated,iphash,listed) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                          (u['uid'], title, about, genre, code, rom, nb, int(public), lic, frm['id'] if frm else None, now, now, ih, listed))
        con.execute('INSERT INTO versions VALUES(?,?,?,?)', (cur.lastrowid, 1, code, now))
        sl = set_slug(con, cur.lastrowid)
        save_thumb(sl, png)      # 絵が 書けなければ 投稿も なかった ことに (commit しない)
        con.commit()
        out({'id': sl, 'url': f'{SITE}/p/{sl}'})
    if a == 'update':
        r = con.execute('SELECT * FROM posts WHERE slug=? AND deleted=0', (q.get('id') or '',)).fetchone()
        if not r:
            fail('見つかりません', '404 Not Found')
        if r['uid'] != u['uid']:
            fail('自分の 作品だけ かえられます', '403 Forbidden')
        title = clean_text(q.get('title'), 60, '題名') or r['title']
        about = clean_text(q['about'], 1000, '説明', multiline=True) if 'about' in q else r['about']
        if len(re.findall(r'https?://', about)) > 3:
            fail('説明の リンクは 3 つまでです')
        public, lic, genre = opts(q, r)
        frm = r['from_id'] and con.execute('SELECT * FROM posts WHERE id=?', (r['from_id'],)).fetchone()
        lic_check(con, q, frm, public, lic)
        code = check_code(q['code']) if q.get('code') else r['code']
        png = png_of(q.get('thumb')) if q.get('thumb') else None
        con.execute('DELETE FROM edits WHERE t<?', (now - 86400,))
        n, first, last = con.execute('SELECT COUNT(*), MIN(t), MAX(t) FROM edits WHERE uid=?', (u['uid'],)).fetchone()
        if n and now - last < UPDATE_INTERVAL:
            too_many(f'続けて かえる ときは {UPDATE_INTERVAL} 秒 あけて ください', last + UPDATE_INTERVAL - now)
        if n >= UPDATE_PER_DAY:
            too_many(f'かえるのは 1 日に {UPDATE_PER_DAY} 回までです', first + 86400 - now)
        changed = code != r['code']
        listed = (q['listed'] == '1') if q.get('listed') in ('0', '1') else bool(r['listed'])      # 公開 / ストック は 人が サイトで えらぶ
        rom, nb = build(con, u, code, now) if changed else (r['rom'], r['bytes'])
        ver = r['version'] + (1 if changed else 0)
        with con:
            con.execute('INSERT INTO edits VALUES(?,?)', (u['uid'], now))
            con.execute('UPDATE posts SET title=?, about=?, genre=?, code=?, rom=?, bytes=?, source_public=?, license=?, version=?, updated=?, listed=?, project=? WHERE id=?',
                        (title, about, genre, code, rom, nb, int(public), lic, ver, now, int(listed), None if changed else r['project'], r['id']))
            if changed:
                con.execute('INSERT INTO versions VALUES(?,?,?,?)', (r['id'], ver, code, now))
        if png:
            save_thumb(r['slug'], png)
        out({'id': r['slug'], 'version': ver, 'changed': changed, 'listed': listed})
    if a == 'mcppub':
        # AI が 作った 作品を: 0 ストックに 入れる (おすすめ) / 1 AI が「公開」と したら そのまま 公開して よい
        with con:
            con.execute('UPDATE mcp_keys SET pub=? WHERE uid=?', (1 if q.get('pub') == '1' else 0, u['uid']))
        out({'ok': True})
    if a == 'mcpkey':
        # AI (Muse など) と つなぐ かぎ。作りなおすと 前の かぎは 使えなく なる。かぎは この とき 1 回だけ 見せる (保存は ハッシュ)
        with con:
            con.execute('DELETE FROM mcp_keys WHERE uid=?', (u['uid'],))
        if q.get('off') == '1':
            out({'ok': True, 'url': ''})
        k = 'h8k_' + secrets.token_urlsafe(24)
        with con:
            con.execute('INSERT INTO mcp_keys VALUES(?,?,?,0,?)', (hashlib.sha256(k.encode()).hexdigest(), u['uid'], now, 1 if q.get('pub') == '1' else 0))
        out({'ok': True, 'url': f'{SITE}/mcp?k={k}'})
    if a == 'delete':
        r = con.execute('SELECT * FROM posts WHERE slug=? AND deleted=0', (q.get('id') or '',)).fetchone()
        if not r:
            fail('見つかりません', '404 Not Found')
        if r['uid'] != u['uid']:
            fail('自分の 作品だけ 消せます', '403 Forbidden')
        delete_post(con, r)
        out({'ok': True})
    fail('使い方が ちがいます')


def delete_post(con, r):
    with con:
        con.execute('UPDATE posts SET deleted=1 WHERE id=?', (r['id'],))
    for n in (f"{r['slug']}.png", f"{r['slug']}-card.png"):
        (THUMB / n).unlink(missing_ok=True)


# ── ページ (/p/<slug>・/u/<name>): index.html に 題と OGP を 入れて 返す ──
def page(con, uri):
    pg = (BASE / 'index.html').read_text(encoding='utf-8')
    e = lambda x: html.escape(x, quote=True)
    m = re.fullmatch(r'/p/([0-9a-f]{10})', uri)
    if m:
        r = post_of(con, m.group(1))
        if not r:
            send(pg, '404 Not Found', 'text/html; charset=utf-8', 'Cache-Control: no-cache\r\n')
        title, desc, url = f"{r['title']} | 8BIT-HUB", (' '.join(r['about'].split())[:150] or f"{r['display'] or r['name']} の ゲーム"), f"{SITE}/p/{r['slug']}"
        v = thumb_ver(r['slug'])
        img = f"{SITE}/uthumb/{r['slug']}-card.png?v={v}" if (THUMB / f"{r['slug']}-card.png").exists() else f"{SITE}/uthumb/{r['slug']}.png?v={v}"
    else:
        m = re.fullmatch(r'/u/([a-z0-9][a-z0-9_-]{2,19})', uri)
        u = m and con.execute('SELECT * FROM users WHERE name=?', (m.group(1),)).fetchone()
        if not u:
            send(pg, '404 Not Found', 'text/html; charset=utf-8', 'Cache-Control: no-cache\r\n')
        title, desc, url, img = f"{u['display'] or u['name']} (@{u['name']}) | 8BIT-HUB", f"{u['display'] or u['name']} の ゲーム", f"{SITE}/u/{u['name']}", 'https://basic-hub.satoru.net/og/default.png'
    meta = (f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="8BIT-HUB">\n'
            f'<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">\n'
            f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{img}">\n'
            f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{e(title)}">\n'
            f'<meta name="twitter:description" content="{e(desc)}">\n<meta name="twitter:image" content="{img}">')
    pg = re.sub(r'<title>.*?</title>', lambda _: meta, pg, count=1, flags=re.S)
    send(pg, ctype='text/html; charset=utf-8', extra='Cache-Control: no-cache\r\n')


def main():
    method = os.environ.get('REQUEST_METHOD', 'GET')
    q = {k: v[0] for k, v in urllib.parse.parse_qs(os.environ.get('QUERY_STRING', '')).items()}
    uri = os.environ.get('DOCUMENT_URI', '')
    now = int(time.time())
    if uri == '/auth/login' and method == 'GET':
        auth_page(q)
    con = db()
    if uri == '/auth' and method == 'GET':
        auth_back(con, q, now)
    if uri.startswith('/p/') or uri.startswith('/u/'):
        page(con, uri)
    api(con, method, q, now)


if __name__ == '__main__':
    try:
        main()
    except SystemExit:
        raise
    except Exception as ex:  # noqa: BLE001
        sys.stderr.write(f'8bit-hub hub.cgi: {ex!r}\n')
        out({'error': 'サーバーで エラーが 起きました'}, '500 Internal Server Error')
