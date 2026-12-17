#!/usr/bin/python3
# 8BIT-HUB の AI 用 API (2026-12-09)。ログインは いらない。
#   POST /api?a=check  本文 = プログラム → {"ok": true, "bytes": 機械語の バイト数} か {"ok": false, "error": "…", "line": 行}
#   POST /api?a=tmp    本文 = プログラム (text/plain か JSON {"code": "..."}) → 変換できたら 24 時間 あずかって {"url": "https://8bit-hub.satoru.net/#t=ID", ...}
#   GET  /api?a=tmp&id=ID → {"code": "..."} (ページが #t= を 開く ときに 使う)
# 変換は tools/check.js (ブラウザの ▶ 実行と 同じ fcjs.js)。あずかった ものは data/tmp/ (一覧には 出ない)。1 つの IP から 1 時間に 40 本まで
import json, os, re, sys, time, secrets, subprocess, urllib.parse, fcntl
E = os.path.dirname(os.path.abspath(__file__)); T = E + '/data/tmp'
q = {k: v[0] for k, v in urllib.parse.parse_qs(os.environ.get('QUERY_STRING', '')).items()}
def out(o, st='200 OK'):
    b = json.dumps(o, ensure_ascii=False).encode()
    sys.stdout.buffer.write(('Status: ' + st + '\r\nContent-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\nAccess-Control-Allow-Origin: *\r\nContent-Length: ' + str(len(b)) + '\r\n\r\n').encode() + b); sys.exit(0)
def body():
    n = int(os.environ.get('CONTENT_LENGTH') or 0)
    if n > 65536: out({'error': 'プログラムが 長すぎます (64KB まで)'}, '413 Payload Too Large')
    raw = sys.stdin.buffer.read(n).decode('utf-8', 'replace') if n else ''
    if 'json' in os.environ.get('CONTENT_TYPE', ''):
        try: raw = json.loads(raw).get('code', '')
        except Exception: out({'error': 'JSON が 読めません'}, '400 Bad Request')
    raw = raw.replace('\r\n', '\n').strip('\n')
    if not raw.strip(): out({'error': 'プログラムが 空です'}, '400 Bad Request')
    return raw
def check(code):
    try: r = subprocess.run(['node', E + '/tools/check.js'], input=code.encode(), capture_output=True, timeout=15)
    except subprocess.TimeoutExpired: return {'ok': False, 'error': '変換に 時間が かかりすぎました'}
    try: return json.loads(r.stdout.decode())
    except Exception: return {'ok': False, 'error': '変換が うまく いきませんでした'}
a = q.get('a', ''); m = os.environ.get('REQUEST_METHOD', 'GET')
if m == 'OPTIONS': out({})
if a == 'check' and m == 'POST': out(check(body()))
if a == 'tmp' and m == 'GET':
    i = q.get('id', '')
    if not re.fullmatch(r'[A-Za-z0-9_-]{6,20}', i) or not os.path.exists(T + '/' + i + '.js'): out({'error': 'ありません (24 時間で 消えます)'}, '404 Not Found')
    out({'code': open(T + '/' + i + '.js', encoding='utf-8').read()})
# MCP (mcp.cgi) が あずかった エディタの ゲーム (7 日)。editor.html#t=ID が 読む
if a == 'etmp' and m == 'GET':
    i = q.get('id', '')
    if not re.fullmatch(r'[A-Za-z0-9_-]{6,20}', i) or not os.path.exists(T + '/' + i + '.re8ed.json'): out({'error': 'ありません (7 日で 消えます)'}, '404 Not Found')
    out({'project': json.load(open(T + '/' + i + '.re8ed.json', encoding='utf-8'))})
if a == 'tmp' and m == 'POST':
    code = body(); os.makedirs(T, exist_ok=True); now = time.time()
    ip = os.environ.get('HTTP_CF_CONNECTING_IP') or os.environ.get('REMOTE_ADDR', '')
    with open(T + '/rate.json', 'a+') as f:
        fcntl.flock(f, fcntl.LOCK_EX); f.seek(0)
        try: r = json.loads(f.read() or '{}')
        except Exception: r = {}
        r = {k: [t for t in v if now - t < 3600] for k, v in r.items()}; r = {k: v for k, v in r.items() if v}
        if len(r.get(ip, [])) >= 40: out({'error': '1 時間に 40 本までです。少し 待って ください'}, '429 Too Many Requests')
        r.setdefault(ip, []).append(now); f.seek(0); f.truncate(); f.write(json.dumps(r))
    for n in os.listdir(T):
        if n.endswith('.js') and now - os.path.getmtime(T + '/' + n) > 86400:
            try: os.remove(T + '/' + n)
            except Exception: pass
    c = check(code)
    if not c.get('ok'): out(c, '422 Unprocessable Entity')
    i = secrets.token_urlsafe(9)
    with open(T + '/' + i + '.js', 'w', encoding='utf-8') as f: f.write(code)
    out({'ok': True, 'id': i, 'url': 'https://8bit-hub.satoru.net/#t=' + i, 'lines': code.count('\n') + 1, 'bytes': c.get('bytes'), 'expires_in': 86400})
out({'error': 'a=check か a=tmp を つかいます (/ai.txt を 見て ください)'}, '400 Bad Request')
