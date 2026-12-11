#!/usr/bin/python3
# 8BIT-HUB の MCP の 窓口 (2026-12-11)。https://8bit-hub.satoru.net/mcp
#   Meta の Muse など、外の AI が つなぐ。Streamable HTTP (POST の JSON-RPC、毎回 1 回きり。セッションは なし)。ログインは いらない
#   道具: get_guide・list_samples・get_sample・check_game・create_game (エディタの データ)、check_program・create_program (作る の プログラム)
#   作った ゲームは data/tmp/ID.re8ed.json に 7 日 あずかり、editor.html#t=ID で ひらく (api.cgi a=etmp で 読む)。プログラムは api.cgi と 同じ data/tmp/ID.js (24 時間、/#t=ID)
#   変換は tools/nge-mcp.js (エディタの ▶ と 同じ) と tools/check.js。1 つの IP から 1 時間に 60 回 まで あずかる
import json, os, re, sys, time, secrets, subprocess, fcntl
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

def read(name): return open(E + '/' + name, encoding='utf-8').read()

PROJECT = {'type': 'object', 'description': 'The whole editor project (see get_guide topic "editor"): {v:1, name, pal, tiles, syms, scenes, songs, global}'}
TOOLS = [
    {'name': 'get_guide', 'title': 'Read the guide',
     'description': 'Read this first. topic "editor" (default): the editor project format for create_game — sprites, tiles, scenes, songs and the ActionScript-like scripts. topic "program": the RE-8 JavaScript dialect and every command (for create_program, and also usable inside editor scripts).',
     'inputSchema': {'type': 'object', 'properties': {'topic': {'type': 'string', 'enum': ['editor', 'program']}, 'lang': {'type': 'string', 'enum': ['en', 'ja'], 'description': 'program guide language (default en)'}}},
     'annotations': {'readOnlyHint': True}},
    {'name': 'list_samples', 'title': 'List sample games',
     'description': 'List the sample game projects (action, shooter, RPG, puzzle, adventure ...). Start from one with get_sample.',
     'inputSchema': {'type': 'object', 'properties': {}}, 'annotations': {'readOnlyHint': True}},
    {'name': 'get_sample', 'title': 'Get a sample project',
     'description': 'Get a complete, working sample project as JSON. Change it (names, pictures, maps, scripts) and pass it to create_game.',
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
    {'name': 'check_program', 'title': 'Check a program',
     'description': 'Compile a plain RE-8 program (the JavaScript dialect from get_guide topic "program") without saving it.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': True}},
    {'name': 'create_program', 'title': 'Create a program',
     'description': 'Compile a plain RE-8 program and store it for 24 hours. Returns url: it runs right away on 8BIT-HUB.',
     'inputSchema': {'type': 'object', 'properties': {'code': {'type': 'string'}}, 'required': ['code']},
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': True}},
]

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
        if a.get('topic', 'editor') == 'program': return read('ai.txt' if a.get('lang') == 'ja' else 'ai-en.txt')
        return read('tools/mcp-editor-guide.md')
    if name == 'list_samples':
        return json.dumps(node(['nge-mcp.js', 'samples']), ensure_ascii=False)
    if name == 'get_sample':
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
                   'instructions': 'Make 8-bit games that run in the browser on 8BIT-HUB. Call get_guide first, then get_sample to start from a working game, '
                                   'edit it, check_game until ok, and create_game. Give the user the editor_url.'})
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
