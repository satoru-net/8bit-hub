#!/usr/bin/python3
# 8BIT-HUB の MCP の 窓口 (2026-12-11)。https://8bit-hub.satoru.net/mcp
#   Meta の Muse など、外の AI が つなぐ。Streamable HTTP (POST の JSON-RPC、毎回 1 回きり。セッションは なし)。ログインは いらない
#   道具: get_guide・list_samples・get_sample・check_game・create_game (エディタの データ)、check_program・create_program (作る の プログラム)
#   作った ゲームは data/tmp/ID.re8ed.json に 7 日 あずかり、editor.html#t=ID で ひらく (api.cgi a=etmp で 読む)。プログラムは api.cgi と 同じ data/tmp/ID.js (24 時間、/#t=ID)
#   変換は tools/nge-mcp.js (エディタの ▶ と 同じ) と tools/check.js。1 つの IP から 1 時間に 60 回 まで あずかる
# 2026-12-11 (後半) 持ち主の 考えで、中心は「JS で 作る」(作る の プログラム。自由度が 高い)。手本は tools/js-samples/ (サイトの 見本ゲームの ソース)。
#   エディタの 形 (create_game・post_game) は えらべる もう 1 つの 道
# 2026-12-11 投稿: 人が 自分の ページで 作った かぎ (/mcp?k=… か Authorization: Bearer …) が あれば、post_game・post_program・my_games が 使える。
#   AI の 作品は posts.ai に AI の 名前 (人の 作品と 分ける)。ふつうは ストック (listed=0、本人だけ 見える)。
#   かぎの 設定で「そのまま 公開して よい」(mcp_keys.pub=1) の 人だけ、publish: true で 公開。公開 / ストックは あとで サイトで 人が かえられる
#   データと 決まりは hub.cgi を そのまま 読みこんで 使う (db・set_slug・save_thumb・投稿の 回数)
import json, os, re, sys, time, secrets, subprocess, fcntl, hashlib, io, base64, importlib.util, importlib.machinery
E = os.path.dirname(os.path.abspath(__file__)); T = E + '/data/tmp'; SITE = 'https://8bit-hub.satoru.net'
VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05']
PROJ_DAYS = 7

def send(st, o=None, extra=''):
    b = b'' if o is None else json.dumps(o, ensure_ascii=False).encode()
    h = 'Status: ' + st + '\r\nCache-Control: no-store\r\nAccess-Control-Allow-Origin: *\r\nAccess-Control-Allow-Headers: Content-Type, Mcp-Session-Id, Mcp-Protocol-Version, Authorization\r\nAccess-Control-Allow-Methods: POST, GET, OPTIONS\r\n' + extra
    if o is not None: h += 'Content-Type: application/json; charset=utf-8\r\n'
    sys.stdout.buffer.write((h + 'Content-Length: ' + str(len(b)) + '\r\n\r\n').encode() + b); sys.exit(0)

def node(args, data=None, timeout=20):
    try: r = subprocess.run(['node', E + '/tools/' + args[0]] + args[1:], input=data, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired: return {'ok': False, 'error': 'took too long to compile (時間が かかりすぎました)'}
    try: return json.loads(r.stdout.decode())
    except Exception: return {'ok': False, 'error': 'compile failed (変換が うまく いきませんでした)'}

def rate():
    os.makedirs(T, exist_ok=True); now = time.time()
    ip = os.environ.get('HTTP_CF_CONNECTING_IP') or os.environ.get('REMOTE_ADDR', '')
    with open(T + '/mcprate.json', 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0)
        try: r = json.loads(f.read() or '{}')
        except Exception: r = {}
        r = {k: [t for t in v if now - t < 3600] for k, v in r.items()}; r = {k: v for k, v in r.items() if v}
        if len(r.get(ip, [])) >= 60: raise Tool('Too many games this hour (60 per hour). Please wait a little.')
        r.setdefault(ip, []).append(now); f.seek(0); f.truncate(); f.write(json.dumps(r))
    for n in os.listdir(T):
        p = T + '/' + n
        try:
            if n.endswith('.re8ed.json') and now - os.path.getmtime(p) > PROJ_DAYS * 86400: os.remove(p)
            elif n.endswith('.js') and now - os.path.getmtime(p) > 86400: os.remove(p)
        except Exception: pass

class Tool(Exception): pass

_hub = None
def hub():
    global _hub
    if not _hub:
        ld = importlib.machinery.SourceFileLoader('hub8', E + '/hub.cgi')
        _hub = importlib.util.module_from_spec(importlib.util.spec_from_loader('hub8', ld)); ld.exec_module(_hub)
    return _hub

def key_user():
    import urllib.parse
    k = re.sub(r'[^A-Za-z0-9_-]', '', (urllib.parse.parse_qs(os.environ.get('QUERY_STRING', '')).get('k') or [''])[0])
    a = os.environ.get('HTTP_AUTHORIZATION', '')
    if not k and a.lower().startswith('bearer '): k = a[7:].strip()
    if not k: return None, None
    con = hub().db()
    r = con.execute('SELECT k.uid, k.pub, u.name, u.display FROM mcp_keys k JOIN users u ON u.uid=k.uid WHERE k.th=?', (hashlib.sha256(k.encode()).hexdigest(),)).fetchone()
    if r:
        with con: con.execute('UPDATE mcp_keys SET used=? WHERE th=?', (int(time.time()), hashlib.sha256(k.encode()).hexdigest()))
    return con, r

NOKEY = ('Posting needs the user\'s own API key. Ask the user to log in at https://8bit-hub.satoru.net/, open their page '
         '(their name at the top right → My games), press "Make an API key" under Connect AI and give you the URL https://8bit-hub.satoru.net/mcp?k=… '
         'to use as this connector. Until then use create_program (a 24-hour link) or create_game (a 7-day editor link).')

def thumb_png(rom):
    r = subprocess.run(['node', E + '/tools/thumb.js'], input=rom, capture_output=True, timeout=30)
    from PIL import Image
    o = io.BytesIO(); Image.open(io.BytesIO(r.stdout)).convert('RGB').save(o, 'PNG', optimize=True); return o.getvalue()

def do_post(a, kind):
    con, u = key_user()
    if not u: raise Tool(NOKEY)
    H = hub(); now = int(time.time())
    title = re.sub(r'\s+', ' ', str(a.get('title') or '')).strip()[:60]
    if not title: raise Tool('title is required')
    about = str(a.get('about') or '').replace('\r\n', '\n').strip()[:1000]
    if len(re.findall(r'https?://', about)) > 3: raise Tool('about: 3 links at most')
    ai = re.sub(r'[\x00-\x1f<>]', '', str(a.get('ai_name') or 'AI')).strip()[:30] or 'AI'
    try: genre = int(a.get('genre') or 0)
    except (TypeError, ValueError): genre = 0
    genre = genre if genre in H.GENRES else 0
    lic = a.get('license') if a.get('license') in H.LICENSES else 'MIT'
    last = con.execute('SELECT MAX(created) FROM posts WHERE uid=?', (u['uid'],)).fetchone()[0] or 0
    if now - last < 10: raise Tool('Wait 10 seconds between posts.')
    for sec, most, name in ((3600, H.POST_PER_HOUR, 'hour'), (86400, H.POST_PER_DAY, 'day')):
        if con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND created>?', (u['uid'], now - sec)).fetchone()[0] >= most:
            raise Tool(f'Too many posts: {most} per {name}.')
    if con.execute('SELECT COUNT(*) FROM posts WHERE uid=? AND deleted=0', (u['uid'],)).fetchone()[0] >= H.POST_TOTAL:
        raise Tool(f'The user has {H.POST_TOTAL} games. Ask them to delete some first.')
    if kind == 'game':
        r = node(['nge-mcp.js', 'build'], project_arg(a), 30)
        if not r.get('ok'): fail(r)
        code, rom, nb, proj = r['code'], base64.b64decode(r['rom']), r['bytes'], json.dumps(r['project'], ensure_ascii=False)
    else:
        code = code_arg(a) + '\n'
        r = node(['build.js'], code.encode(), 20)
        if not r.get('ok'): fail(r)
        rom, nb, proj = base64.b64decode(r['rom']), int(r.get('bytes') or 0), None
    png = thumb_png(rom)
    listed = 1 if (a.get('publish') is True and u['pub']) else 0
    con.execute('BEGIN IMMEDIATE')
    cur = con.execute('INSERT INTO posts(uid,title,about,genre,code,rom,bytes,source_public,license,created,updated,iphash,ai,listed,project) VALUES(?,?,?,?,?,?,?,1,?,?,?,?,?,?,?)',
                      (u['uid'], title, about, genre, code, rom, nb, lic, now, now, H.iphash(), ai, listed, proj))
    con.execute('INSERT INTO versions VALUES(?,?,?,?)', (cur.lastrowid, 1, code, now))
    sl = H.set_slug(con, cur.lastrowid); H.save_thumb(sl, png); con.commit()
    note = ('Published: everyone can play it.' if listed else
            'Saved to the user\'s stock (only they can see it). They can play it and choose "Publish" on their page.'
            + (' (They have not allowed AI to publish directly.)' if a.get('publish') is True and not u['pub'] else ''))
    return json.dumps({'ok': True, 'id': sl, 'url': SITE + '/p/' + sl, 'status': 'public' if listed else 'stock', 'my_page': SITE + '/u/' + u['name'],
                       'editor_url': SITE + '/editor.html#p=' + sl if kind == 'game' else None, 'bytes': nb, 'note': note}, ensure_ascii=False)

def my_games():
    con, u = key_user()
    if not u: raise Tool(NOKEY)
    rows = con.execute("SELECT slug, title, ai, listed, created FROM posts WHERE uid=? AND deleted=0 ORDER BY created DESC LIMIT 50", (u['uid'],)).fetchall()
    return json.dumps({'user': u['name'], 'can_publish': bool(u['pub']), 'games': [{'id': r['slug'], 'title': r['title'], 'url': SITE + '/p/' + r['slug'],
        'status': 'public' if r['listed'] else 'stock', 'by_ai': r['ai'] or None} for r in rows]}, ensure_ascii=False)

def read(name): return open(E + '/' + name, encoding='utf-8').read()

PROJECT = {'type': 'object', 'description': 'The whole editor project (see get_guide topic "editor"): {v:1, name, pal, tiles, syms, scenes, songs, global}'}
TOOLS = [
    {'name': 'get_guide', 'title': 'Read the guide',
     'description': 'Read this first. topic "program" (default): the RE-8 JavaScript dialect and every command — the main, most flexible way to make a game (create_program / post_program). topic "editor": the optional editor project format (sprites, tiles, scenes, ActionScript-like scripts) for create_game / post_game.',
     'inputSchema': {'type': 'object', 'properties': {'topic': {'type': 'string', 'enum': ['editor', 'program']}, 'lang': {'type': 'string', 'enum': ['en', 'ja'], 'description': 'program guide language (default en)'}}},
     'annotations': {'readOnlyHint': True}},
    {'name': 'list_examples', 'title': 'List example programs',
     'description': 'List complete example games written in RE-8 JavaScript (breakout, invaders, snake, reversi, platformer ...). Read one with get_example to learn the patterns.',
     'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'get_example', 'title': 'Read an example program',
     'description': 'Get the full source of an example game (RE-8 JavaScript). Borrow its structure, then write your own game and check it with check_program.',
     'inputSchema': {'type': 'object', 'properties': {'id': {'type': 'string', 'description': 'id from list_examples, e.g. "breakout", "invader", "jumpcoin"'}}, 'required': ['id']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'list_editor_samples', 'title': 'List editor sample projects',
     'description': 'Optional editor format: list the sample editor projects (action, shooter, RPG, puzzle, adventure ...). Get one with get_editor_sample.',
     'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'get_editor_sample', 'title': 'Get an editor sample project',
     'description': 'Optional editor format: get a complete, working editor project as JSON. Change it and pass it to create_game or post_game.',
     'inputSchema': {'type': 'object', 'properties': {'id': {'type': 'string', 'description': 'sample id from list_samples, e.g. "first", "action", "shooter", "rpg", "puzzle"'}}, 'required': ['id']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'check_game', 'title': 'Check a game',
     'description': 'Compile an editor project to an 8-bit ROM without saving it. Returns ok and the program size, or the error with where (character / scene) and line.',
     'inputSchema': {'type': 'object', 'properties': {'project': PROJECT}, 'required': ['project']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'create_game', 'title': 'Create a game',
     'description': 'Compile an editor project and store it for 7 days. Returns editor_url: give it to the user — it opens the game in the 8BIT-HUB editor, where ▶ Test plays it and everything can be edited and saved.',
     'inputSchema': {'type': 'object', 'properties': {'project': PROJECT}, 'required': ['project']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
    {'name': 'post_game', 'title': 'Post a game to the user\'s list',
     'description': 'Post an editor project as the user\'s game on 8BIT-HUB, marked as made by AI. It goes to the user\'s stock (private list) where they can play it and choose to publish it. '
                    'Needs the connector URL with the user\'s key (/mcp?k=...). Check it with check_game first.',
     'inputSchema': {'type': 'object', 'properties': dict(project=PROJECT, **{'title': {'type': 'string', 'description': 'game title (60 chars max)'}, 'about': {'type': 'string', 'description': 'how to play, 1000 chars max'},
                       'genre': {'type': 'integer', 'description': '0 action, 2 puzzle/board, 3 adventure/RPG, 4 sports/versus, 6 music'},
                       'ai_name': {'type': 'string', 'description': 'your name as an AI, e.g. "Meta Muse" (shown on the game as made by AI)'},
                       'publish': {'type': 'boolean', 'description': 'true only if the user asked to publish it now. Works only if the user allowed it; otherwise it goes to their stock.'}}), 'required': ['project', 'title']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
    {'name': 'post_program', 'title': 'Post a program to the user\'s list',
     'description': 'Like post_game, for a plain RE-8 program (get_guide topic "program").',
     'inputSchema': {'type': 'object', 'properties': dict(code={'type': 'string'}, **{'title': {'type': 'string', 'description': 'game title (60 chars max)'}, 'about': {'type': 'string', 'description': 'how to play, 1000 chars max'},
                       'genre': {'type': 'integer', 'description': '0 action, 2 puzzle/board, 3 adventure/RPG, 4 sports/versus, 6 music'},
                       'ai_name': {'type': 'string', 'description': 'your name as an AI, e.g. "Meta Muse" (shown on the game as made by AI)'},
                       'publish': {'type': 'boolean', 'description': 'true only if the user asked to publish it now. Works only if the user allowed it; otherwise it goes to their stock.'}}), 'required': ['code', 'title']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
    {'name': 'my_games', 'title': 'List the user\'s games',
     'description': 'List the games on the user\'s 8BIT-HUB page (public and stock). Needs the user\'s key.',
     'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'check_program', 'title': 'Check a program',
     'description': 'Compile a plain RE-8 program (the JavaScript dialect from get_guide topic "program") without saving it.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'create_program', 'title': 'Create a program',
     'description': 'Compile a plain RE-8 program and store it for 24 hours. Returns url: it runs right away on 8BIT-HUB.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
]

# JS (プログラム) の 道具を 先に ならべる
ORDER = ['get_guide', 'list_examples', 'get_example', 'check_program', 'create_program', 'post_program', 'my_games',
         'list_editor_samples', 'get_editor_sample', 'check_game', 'create_game', 'post_game']
TOOLS.sort(key=lambda t: ORDER.index(t['name']))

def project_arg(a):
    p = a.get('project')
    if isinstance(p, str):
        try: p = json.loads(p)
        except Exception: raise Tool('project is not valid JSON')
    if not isinstance(p, dict): raise Tool('project must be an object')
    b = json.dumps(p, ensure_ascii=False).encode()
    if len(b) > 600000: raise Tool('project is too large (600KB max)')
    return b

def code_arg(a):
    c = str(a.get('code') or '').replace('\r\n', '\n').strip('\n')
    if not c.strip(): raise Tool('code is empty')
    if len(c.encode()) > 65536: raise Tool('code is too long (64KB max)')
    return c

def fail(r): raise Tool(json.dumps({k: r.get(k) for k in ('error', 'where', 'line') if r.get(k) is not None}, ensure_ascii=False))

def call(name, a):
    if name == 'get_guide':
        if a.get('topic', 'program') != 'editor': return read('ai.txt' if a.get('lang') == 'ja' else 'ai-en.txt')
        return read('tools/mcp-editor-guide.md')
    if name == 'list_examples':
        return json.dumps([{'id': k, **v} for k, v in json.load(open(E + '/tools/js-samples/index.json', encoding='utf-8')).items()
                                                                              if os.path.exists(E + '/tools/js-samples/' + k + '.js')], ensure_ascii=False)
    if name == 'get_example':
        i = str(a.get('id', ''))
        if not re.fullmatch(r'[a-z0-9]{1,20}', i) or not os.path.exists(E + '/tools/js-samples/' + i + '.js'): raise Tool('unknown example id (see list_examples)')
        return read('tools/js-samples/' + i + '.js')
    if name in ('list_samples', 'list_editor_samples'):
        return json.dumps(node(['nge-mcp.js', 'samples']), ensure_ascii=False)
    if name in ('get_sample', 'get_editor_sample'):
        i = str(a.get('id', ''))
        if not re.fullmatch(r'[a-z]{1,20}', i): raise Tool('unknown sample id (see list_samples)')
        r = node(['nge-mcp.js', 'sample', i])
        if 'error' in r: raise Tool('unknown sample id (see list_samples)')
        return json.dumps(r, ensure_ascii=False)
    if name in ('check_game', 'create_game'):
        b = project_arg(a)
        if name == 'create_game': rate()
        r = node(['nge-mcp.js', 'check'], b, 30)
        if not r.get('ok'): fail(r)
        if name == 'check_game': return json.dumps({'ok': True, 'bytes': r.get('bytes')})
        i = secrets.token_urlsafe(9)
        with open(T + '/' + i + '.re8ed.json', 'w', encoding='utf-8') as f: json.dump(r['project'], f, ensure_ascii=False)
        return json.dumps({'ok': True, 'id': i, 'editor_url': SITE + '/editor.html#t=' + i, 'bytes': r.get('bytes'), 'expires_in_days': PROJ_DAYS,
                           'note': 'Open editor_url and press ▶ Test (▶ テスト) to play. The game is saved in that browser; ≡ → Save file keeps a copy.'}, ensure_ascii=False)
    if name == 'post_game': return do_post(a, 'game')
    if name == 'post_program': return do_post(a, 'program')
    if name == 'my_games': return my_games()
    if name in ('check_program', 'create_program'):
        c = code_arg(a)
        if name == 'create_program': rate()
        r = node(['check.js'], c.encode(), 15)
        if not r.get('ok'): fail(r)
        if name == 'check_program': return json.dumps({'ok': True, 'bytes': r.get('bytes')})
        i = secrets.token_urlsafe(9)
        with open(T + '/' + i + '.js', 'w', encoding='utf-8') as f: f.write(c)
        return json.dumps({'ok': True, 'id': i, 'url': SITE + '/#t=' + i, 'bytes': r.get('bytes'), 'expires_in': 86400})
    raise KeyError(name)

def handle(m):
    if not isinstance(m, dict) or m.get('jsonrpc') != '2.0' or not isinstance(m.get('method'), str):
        return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid Request'}}
    mid, meth, pr = m.get('id'), m['method'], m.get('params') or {}
    if 'id' not in m: return None  # notifications/initialized など
    ok = lambda res: {'jsonrpc': '2.0', 'id': mid, 'result': res}
    if meth == 'initialize':
        v = pr.get('protocolVersion')
        return ok({'protocolVersion': v if v in VERSIONS else VERSIONS[0], 'capabilities': {'tools': {'listChanged': False}},
                   'serverInfo': {'name': '8bit-hub', 'title': '8BIT-HUB game maker', 'version': '1.0.0', 'websiteUrl': SITE + '/'},
                   'instructions': 'Make 8-bit games that run in the browser on 8BIT-HUB. Main way: write RE-8 JavaScript. Call get_guide (program), read an example with '
                                   'list_examples / get_example, write the game, check_program until ok, then create_program (a link that runs at once, 24 h) or, '
                                   'when this connector has the user\'s key, post_program (the game goes to the user\'s list marked as made by AI; the user decides '
                                   'whether to publish it). Optional: the visual editor format (get_guide topic "editor", create_game / post_game). Give the user the link. '
                                   'Make original games: never use the names, characters, art, music or levels of existing games (e.g. call a box-pushing puzzle "Box Push", not "Sokoban").'})
    if meth == 'ping': return ok({})
    if meth == 'tools/list': return ok({'tools': TOOLS})
    if meth == 'tools/call':
        try: text = call(pr.get('name'), pr.get('arguments') or {})
        except KeyError: return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32602, 'message': 'Unknown tool: ' + str(pr.get('name'))}}
        except Tool as e: return ok({'content': [{'type': 'text', 'text': str(e)}], 'isError': True})
        return ok({'content': [{'type': 'text', 'text': text}], 'isError': False})
    if meth in ('resources/list', 'prompts/list'): return ok({meth.split('/')[0]: []})
    return {'jsonrpc': '2.0', 'id': mid, 'error': {'code': -32601, 'message': 'Method not found: ' + meth}}

meth = os.environ.get('REQUEST_METHOD', 'GET')
if meth == 'OPTIONS': send('204 No Content')
if meth == 'DELETE': send('405 Method Not Allowed', extra='Allow: POST\r\n')
if meth != 'POST':
    if 'text/event-stream' in os.environ.get('HTTP_ACCEPT', ''): send('405 Method Not Allowed', extra='Allow: POST\r\n')
    send('200 OK', {'name': '8BIT-HUB MCP', 'transport': 'streamable-http (POST JSON-RPC)', 'url': SITE + '/mcp', 'tools': [t['name'] for t in TOOLS]})
n = int(os.environ.get('CONTENT_LENGTH') or 0)
if n > 700000: send('413 Payload Too Large', {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'request too large'}})
try: msg = json.loads(sys.stdin.buffer.read(n).decode('utf-8'))
except Exception: send('400 Bad Request', {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Parse error'}})
if isinstance(msg, list):
    res = [r for r in (handle(x) for x in msg) if r is not None]
    if res: send('200 OK', res)
    send('202 Accepted')
r = handle(msg)
if r is None: send('202 Accepted')
send('200 OK', r)
