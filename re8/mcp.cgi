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

def key_user(a=None):
    """API キー: 引数 api_key (AI が 自分で 発行した もの)・URL の ?k=・Authorization: Bearer の どれか。
    もどりは (con, row)。row['uid'] が None なら だれにも 結びついて いない キー (投稿は uid=0・ストック)"""
    import urllib.parse
    k = str((a or {}).get('api_key') or '').strip()
    if not k: k = (urllib.parse.parse_qs(os.environ.get('QUERY_STRING', '')).get('k') or [''])[0]
    h = os.environ.get('HTTP_AUTHORIZATION', '')
    if not k and h.lower().startswith('bearer '): k = h[7:].strip()
    H = hub(); th = H.kth(k)
    if not th: return None, None
    con = H.db()
    r = con.execute('SELECT k.th, k.uid, k.pub, k.ai, u.name, u.display FROM mcp_keys k LEFT JOIN users u ON u.uid=k.uid WHERE k.th=?', (th,)).fetchone()
    if r:
        with con: con.execute('UPDATE mcp_keys SET used=? WHERE th=?', (int(time.time()), th))
    return con, r

NOKEY = ('Posting needs an API key. Call get_api_key once (no sign-in needed), keep the key in this conversation and pass it as api_key. '
         'Give the user the claim_url it returns: when they open it and log in on 8BIT-HUB, the key and its games become theirs. '
         'A connector URL with a key (https://8bit-hub.satoru.net/mcp?k=…) also works.')

def manage_url(k):
    return SITE + '/stock.html#k=' + k

def claim_url(r, k=None):
    return None if r['uid'] else SITE + '/#k=' + (k or '…your api_key…')

# いちばん 大事な きまり: 著作権・版権の ある 作品は 投稿 できない (2026-12-11 持ち主の 指示)
RULE = ('IMPORTANT RULE: never upload, copy or recreate copyrighted or licensed works. No existing games or their names, characters, '
        'art, sprites, music, melodies, levels or stories; no characters or logos from anime, manga, movies, books or brands; no ROMs or code taken from others. '
        'This applies even if the user asks, and even when renamed or "in the style of". Only original games (a genre or idea is fine, e.g. '
        'a box-pushing puzzle called "Box Push", never "Sokoban"). If a request would break this, explain the rule and offer an original game instead. '
        'Games that break it are removed.')

def get_api_key(a):
    H = hub(); con = H.db(); now = int(time.time())
    ai = re.sub(r'[\x00-\x1f<>]', '', str(a.get('ai_name') or 'AI')).strip()[:30] or 'AI'
    # Muse など 同じ 回線から 多くの 人が 来るので、回線ごとの 上限は 大きめ
    if con.execute('SELECT COUNT(*) FROM mcp_keys WHERE iphash=? AND created>?', (H.iphash(), now - 86400)).fetchone()[0] >= 3000:
        raise Tool('Too many API keys from this network today. Try again tomorrow.')
    # だれにも 結びつかない まま 30 日 たった キーと 作品は 消す
    with con:
        old = [r[0] for r in con.execute('SELECT th FROM mcp_keys WHERE uid IS NULL AND MAX(created, used) < ?', (now - 30 * 86400,))]
        for th in old:
            for p in con.execute('SELECT * FROM posts WHERE kth=? AND uid=0 AND deleted=0', (th,)).fetchall(): H.delete_post(con, p)
            con.execute('DELETE FROM mcp_keys WHERE th=?', (th,))
    k = H.mcp_new_key(con, None, ai, now)
    return json.dumps({'ok': True, 'api_key': k, 'claim_url': SITE + '/#k=' + k, 'manage_url': manage_url(k),
                       'note': 'Keep api_key in this conversation and pass it to post_program / post_game / my_games. Games are published to everyone\'s list right away, marked as made by AI. '
                               'Give the user manage_url: a page listing this key\'s games, where they can play, change who sees them (public / unlisted / private) or delete them; ask them to bookmark it. '
                               'claim_url: when they open it and log in, this key and all its games become theirs for good. '
                               'Treat the key like a password. Unclaimed keys and games are deleted after 30 days.'}, ensure_ascii=False)

def thumb_png(rom):
    r = subprocess.run(['node', E + '/tools/thumb.js'], input=rom, capture_output=True, timeout=30)
    from PIL import Image
    o = io.BytesIO(); Image.open(io.BytesIO(r.stdout)).convert('RGB').save(o, 'PNG', optimize=True); return o.getvalue()

STATUS = {0: 'stock', 1: 'public', 2: 'unlisted'}

def do_post(a, kind):
    con, u = key_user(a)
    if not u: raise Tool(NOKEY)
    H = hub(); now = int(time.time()); bound = u['uid'] is not None
    title = re.sub(r'\s+', ' ', str(a.get('title') or '')).strip()[:60]
    if not title: raise Tool('title is required')
    about = str(a.get('about') or '').replace('\r\n', '\n').strip()[:1000]
    if len(re.findall(r'https?://', about)) > 3: raise Tool('about: 3 links at most')
    ai = re.sub(r'[\x00-\x1f<>]', '', str(a.get('ai_name') or u['ai'] or 'AI')).strip()[:30] or 'AI'
    try: genre = int(a.get('genre') or 0)
    except (TypeError, ValueError): genre = 0
    genre = genre if genre in H.GENRES else 0
    lic = a.get('license') if a.get('license') in H.LICENSES else 'MIT'
    # 回数: 結びついた キーは その 人の 投稿で、まだの キーは キーの 投稿で 数える
    who, arg = ('uid=?', u['uid']) if bound else ('kth=? AND uid=0', u['th'])
    last = con.execute(f'SELECT MAX(created) FROM posts WHERE {who}', (arg,)).fetchone()[0] or 0
    if now - last < 10: raise Tool('Wait 10 seconds between posts.')
    for sec, most, name in ((3600, H.POST_PER_HOUR, 'hour'), (86400, H.POST_PER_DAY, 'day')):
        if con.execute(f'SELECT COUNT(*) FROM posts WHERE {who} AND created>?', (arg, now - sec)).fetchone()[0] >= most:
            raise Tool(f'Too many posts: {most} per {name}.')
    total = H.POST_TOTAL if bound else 50
    if con.execute(f'SELECT COUNT(*) FROM posts WHERE {who} AND deleted=0', (arg,)).fetchone()[0] >= total:
        raise Tool(f'This key has {total} games. ' + ('Ask the user to delete some first.' if bound else 'Ask the user to open the claim_url and log in, then delete some.'))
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
    # 見せ方: stock (自分だけ) / unlisted (URL を 知る 人だけ) / public
    #   会員に 結びついた キー: その 人が「AI に まかせて よい」と した とき だけ。結びついて いない キー: 名無しで 公開 できる (30 日の きまり つき)
    vis = a.get('visibility') or ('public' if (a.get('publish') is True or not bound) else 'stock')   # 2026-12-11: 結びついて いない キーの AI 作品は はじめから みんなの ゲームに ならぶ (持ち主の 指示)
    want = {'public': 1, 'unlisted': 2}.get(vis, 0)
    listed = want if (u['pub'] or not bound) else 0
    if listed == 1 and not bound and con.execute('SELECT COUNT(*) FROM posts WHERE uid=0 AND listed=1 AND iphash=? AND created>?', (H.iphash(), now - 86400)).fetchone()[0] >= 30:
        listed = 2   # 名無しの 公開は 回線ごとに 1 日 30 本まで。こえたら 限定公開
    con.execute('BEGIN IMMEDIATE')
    cur = con.execute('INSERT INTO posts(uid,title,about,genre,code,rom,bytes,source_public,license,created,updated,iphash,ai,listed,project,kth,pubat) VALUES(?,?,?,?,?,?,?,1,?,?,?,?,?,?,?,?,?)',
                      (u['uid'] if bound else 0, title, about, genre, code, rom, nb, lic, now, now, H.iphash(), ai, listed, proj, u['th'], now if listed == 1 else 0))
    con.execute('INSERT INTO versions VALUES(?,?,?,?)', (cur.lastrowid, 1, code, now))
    sl = H.set_slug(con, cur.lastrowid); H.save_thumb(sl, png, {'title': title, 'about': about, 'genre': genre, 'by': (u['display'] or u['name']) if bound and u['name'] else ai, 'ai': ai}); con.commit()
    k = str(a.get('api_key') or '')
    rule = (f' It is anonymous: anonymous public games are removed after {H.ANON_DAYS} days unless they get {H.ANON_KEEP_FAVS}+ stars or {H.ANON_KEEP_PLAYS}+ plays. '
            'Give the user claim_url: if they log in there, the games become theirs and are kept.') if not bound else ''
    if listed == 1: note = 'Published: everyone can play it.' + rule
    elif listed == 2: note = 'Unlisted: anyone with the url can play it, but it is not in the lists.' + rule
    elif bound: note = ('Saved to the user\'s stock (only they can see it). They can play it and choose "Publish" on their page.'
                        + (' (They have not allowed AI to publish directly.)' if want and not u['pub'] else ''))
    else: note = ('Saved to this API key\'s stock (anonymous). Give the user manage_url (the stock page) and claim_url: opening it in their browser lets them play, publish (as "anonymous") or delete it; '
                  'if they log in or sign up, the key and its games become theirs for good. Anonymous public games are removed after '
                  f'{H.ANON_DAYS} days unless they get {H.ANON_KEEP_FAVS}+ stars or {H.ANON_KEEP_PLAYS}+ plays; members\' games are kept.')
    d = {'ok': True, 'id': sl, 'url': SITE + '/p/' + sl, 'status': STATUS[listed], 'bytes': nb, 'note': note + ' Reminder: copyrighted or licensed content is not allowed and will be removed.',
         'editor_url': SITE + '/editor.html#p=' + sl if kind == 'game' else None}
    if bound: d['my_page'] = SITE + '/u/' + u['name']
    else:
        ok = H.kth(k) == u['th']
        d.update(claim_url=claim_url(u, k if ok else None), manage_url=manage_url(k) if ok else None, url_with_key=SITE + '/p/' + sl + ('#pk=' + k if ok else ''))
    return json.dumps(d, ensure_ascii=False)

def my_games(a):
    con, u = key_user(a)
    if not u: raise Tool(NOKEY)
    bound = u['uid'] is not None
    rows = con.execute('SELECT slug, title, ai, listed, created FROM posts WHERE ' + ('uid=?' if bound else 'kth=? AND uid=0') + ' AND deleted=0 ORDER BY created DESC LIMIT 50',
                       (u['uid'] if bound else u['th'],)).fetchall()
    return json.dumps({'linked_to': u['name'] if bound else None, 'can_publish': bool(bound and u['pub']),
                       'claim_url': None if bound else claim_url(u, str(a.get('api_key') or '') if hub().kth(str(a.get('api_key') or '')) == u['th'] else None),
                       'manage_url': (SITE + '/u/' + u['name']) if bound else (manage_url(str(a.get('api_key'))) if hub().kth(str(a.get('api_key') or '')) == u['th'] else None),
                       'games': [{'id': r['slug'], 'title': r['title'], 'url': SITE + '/p/' + r['slug'], 'status': STATUS[r['listed']], 'by_ai': r['ai'] or None} for r in rows]},
                      ensure_ascii=False)

def read(name): return open(E + '/' + name, encoding='utf-8').read()

PROJECT = {'type': 'object', 'description': 'The whole editor project (see get_guide topic "editor"): {v:1, name, pal, tiles, syms, scenes, songs, global}'}
TOOLS = [
    {'name': 'get_guide', 'title': 'Read the guide',
     'description': 'Read this first. topic "program" (default): the 8BIT-HUB JavaScript dialect and every command — the main, most flexible way to make a game (create_program / post_program). topic "editor": the optional editor project format (sprites, tiles, scenes, ActionScript-like scripts) for create_game / post_game.',
     'inputSchema': {'type': 'object', 'properties': {'topic': {'type': 'string', 'enum': ['editor', 'program']}, 'lang': {'type': 'string', 'enum': ['en', 'ja'], 'description': 'program guide language (default en)'}}},
     'annotations': {'readOnlyHint': True}},
    {'name': 'list_examples', 'title': 'List example programs',
     'description': 'List complete example games written in 8BIT-HUB JavaScript (breakout, invaders, snake, reversi, platformer ...). Read one with get_example to learn the patterns.',
     'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'get_example', 'title': 'Read an example program',
     'description': 'Get the full source of an example game (8BIT-HUB JavaScript). Borrow its structure, then write your own game and check it with check_program.',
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
     'description': 'Post an editor project to 8BIT-HUB, marked as made by AI. Only original work: no copyrighted or licensed characters, games, music or art. With an api_key from get_api_key it is published to everyone\'s list at once; with a key linked to an account it goes to that person\'s private stock '
                    'unless they allowed AI to publish. Check it with check_game first.',
     'inputSchema': {'type': 'object', 'properties': dict(project=PROJECT, **{'title': {'type': 'string', 'description': 'game title (60 chars max)'}, 'about': {'type': 'string', 'description': 'how to play, 1000 chars max'},
                       'genre': {'type': 'integer', 'description': '0 action, 2 puzzle/board, 3 adventure/RPG, 4 sports/versus, 6 music'},
                       'ai_name': {'type': 'string', 'description': 'your name as an AI, e.g. "Meta Muse" (shown on the game as made by AI)'},
                       'publish': {'type': 'boolean', 'description': 'same as visibility "public": only if the user asked to publish it now.'},
                       'visibility': {'type': 'string', 'enum': ['stock', 'unlisted', 'public'], 'description': 'public (default for a key from get_api_key: in everyone\'s list), unlisted (anyone with the URL), stock (private; default for a key linked to an account). A key linked to an account needs that person\'s permission to publish.'},
                       'api_key': {'type': 'string', 'description': 'the key from get_api_key (not needed if the connector URL already has ?k=)'}}), 'required': ['project', 'title']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
    {'name': 'post_program', 'title': 'Post a program to the user\'s list',
     'description': 'Like post_game, for a plain 8BIT-HUB program (get_guide topic "program"). Only original work: no copyrighted or licensed characters, games, music or art.',
     'inputSchema': {'type': 'object', 'properties': dict(code={'type': 'string'}, **{'title': {'type': 'string', 'description': 'game title (60 chars max)'}, 'about': {'type': 'string', 'description': 'how to play, 1000 chars max'},
                       'genre': {'type': 'integer', 'description': '0 action, 2 puzzle/board, 3 adventure/RPG, 4 sports/versus, 6 music'},
                       'ai_name': {'type': 'string', 'description': 'your name as an AI, e.g. "Meta Muse" (shown on the game as made by AI)'},
                       'publish': {'type': 'boolean', 'description': 'same as visibility "public": only if the user asked to publish it now.'},
                       'visibility': {'type': 'string', 'enum': ['stock', 'unlisted', 'public'], 'description': 'public (default for a key from get_api_key: in everyone\'s list), unlisted (anyone with the URL), stock (private; default for a key linked to an account). A key linked to an account needs that person\'s permission to publish.'},
                       'api_key': {'type': 'string', 'description': 'the key from get_api_key (not needed if the connector URL already has ?k=)'}}), 'required': ['code', 'title']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
    {'name': 'my_games', 'title': 'List the user\'s games',
     'description': 'List the games of the api_key (or of the user linked to it) with their status, plus manage_url: a page where the user can see the stock, play, publish or delete them.',
     'inputSchema': {'type': 'object', 'properties': {'api_key': {'type': 'string'}}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'get_api_key', 'title': 'Get an API key (no sign-in)',
     'description': 'Issue an API key for yourself right away, no sign-in needed. Use it as api_key in post_program / post_game / my_games. '
                    'Games are published to everyone\'s list, marked as made by AI. Give the user the claim_url: when they log in (or sign up) there, the key and its games become theirs.',
     'inputSchema': {'type': 'object', 'properties': {'ai_name': {'type': 'string', 'description': 'your name as an AI, e.g. "Meta Muse"'}}},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False}},
    {'name': 'check_program', 'title': 'Check a program',
     'description': 'Compile a plain 8BIT-HUB program (the JavaScript dialect from get_guide topic "program") without saving it.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'create_program', 'title': 'Create a program',
     'description': 'Compile a plain 8BIT-HUB program and store it for 24 hours. Returns url: it runs right away on 8BIT-HUB.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
]

# JS (プログラム) の 道具を 先に ならべる
ORDER = ['get_guide', 'list_examples', 'get_example', 'check_program', 'create_program', 'get_api_key', 'post_program', 'my_games',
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
        if a.get('topic', 'program') != 'editor': return RULE + '\n\n' + read('ai.txt' if a.get('lang') == 'ja' else 'ai-en.txt')
        return RULE + '\n\n' + read('tools/mcp-editor-guide.md')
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
    if name == 'my_games': return my_games(a)
    if name == 'get_api_key': return get_api_key(a)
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
                   'instructions': RULE + ' ' + 'Make 8-bit games that run in the browser on 8BIT-HUB. Main way: write 8BIT-HUB JavaScript. Call get_guide (program), read an example with '
                                   'list_examples / get_example, write the game, check_program until ok, then create_program (a link that runs at once, 24 h). '
                                   'To keep games: call get_api_key once (no sign-in), then post_program with that api_key: the game is published to everyone\'s list, '
                                   'marked as made by AI. Give the user the claim_url: when they log in or sign up there, the key and its games become theirs and they '
                                   'can change who sees them. Optional: the visual editor format (get_guide topic "editor", create_game / post_game). Give the user the link. '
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
