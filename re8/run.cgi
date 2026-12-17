#!/usr/bin/python3
# 8BIT-HUB (実験): 8bit-hub.satoru.net/run/ID の ページ。index.html に、その ゲームの 名前・説明・カードの 絵 (card/ID.png) を 入れて 返す
# (X や LINE などの カードは JavaScript を 動かさないので、サーバーで 入れる。ゲームの 一覧は pub/list.json = 同意を 得た ものだけ)
import html, json, os, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
U = 'https://8bit-hub.satoru.net/'


def send(body, status='200 OK'):
    b = body.encode()
    sys.stdout.buffer.write(f'Status: {status}\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-cache\r\n'
                            f'Content-Length: {len(b)}\r\n\r\n'.encode() + b)


page = (BASE / 'index.html').read_text(encoding='utf-8')
uri = os.environ.get('DOCUMENT_URI') or os.environ.get('REQUEST_URI', '')
# 検索の ページ /search?q=… (作者の 名前から とぶ)。題だけ 入れて、検索は ページの JS が する
if uri.split('?')[0] == '/search':
    from urllib.parse import parse_qs
    q = (parse_qs(os.environ.get('QUERY_STRING', '')).get('q') or [''])[0].strip()[:60]
    e = lambda x: html.escape(x, quote=True)
    t = (f'「{q}」の ゲーム | 8BIT-HUB' if q else '検索 | 8BIT-HUB')
    meta = (f'<title>{e(t)}</title>\n<meta property="og:type" content="website">\n<meta property="og:site_name" content="8BIT-HUB">\n'
            f'<meta property="og:title" content="{e(t)}">\n<meta name="robots" content="noindex">')
    send(re.sub(r'<title>.*?</title>(\s*<!--topog-->.*?<!--/topog-->)?', lambda _: meta, page, count=1, flags=re.S))
    sys.exit(0)
m = re.search(r'/run/([A-Za-z0-9_.-]{1,40})$', uri)
gid = m.group(1) if m else ''
# 公開して いる ゲーム (作者の 同意を 得た もの) は pub/list.json に ある。ほかは 名前を 出さない
try:
    PUBL = json.loads((BASE / 'pub' / 'list.json').read_text(encoding='utf-8'))
except Exception:
    PUBL = {}
b = re.search(r'data-rom="[^"]*/' + re.escape(gid) + r'\.nes"><img[^>]*><span>(.*?)</span>', PUBL.get('html', '')) if gid else None
# 外した 日本語版 (ID_ja) は、元の 版の ページへ うつす (前に 配った リンクを 404 に しない)
if not b and gid.endswith('_ja') and re.search(r'data-rom="[^"]*/' + re.escape(gid[:-3]) + r'\.nes"', PUBL.get('html', '')):
    sys.stdout.buffer.write(f'Status: 301 Moved Permanently\r\nLocation: {U}run/{gid[:-3]}\r\nContent-Length: 0\r\n\r\n'.encode())
    sys.exit(0)
if not b:
    send(page, '404 Not Found')
    sys.exit(0)
full = html.unescape(b.group(1))
name = full.split(' (')[0]
goal = PUBL.get('howto', {}).get(gid, {}).get('goal', '')
e = lambda x: html.escape(x, quote=True)
# 元の タイトルも 題に 入れる (「走れ秘書！ / Zooming Secretary | 8BIT-HUB」)。名前と 同じ ときは 入れない。index.html の setHash と 同じ 形に する
orig = re.sub(r' \([^()]*\)$', '', PUBL.get('howto', {}).get(gid, {}).get('orig') or '')
title = name + (f' / {orig}' if orig and orig.lower() not in name.lower() else '') + ' | 8BIT-HUB'
desc = goal or full
url = f'{U}run/{gid}'
card = BASE / 'card' / f'{gid}.png'
img = f'{U}card/{gid}.png?v={int(card.stat().st_mtime)}' if card.exists() else 'https://basic-hub.satoru.net/og/default.png'
# ?s=ID: 遊んで いる 人が X に 出した スクショ (shot.cgi が data/shot/ に 置いた 1200×630 の 絵) を カードに
from urllib.parse import parse_qs
sid = (parse_qs(os.environ.get('QUERY_STRING', '')).get('s') or [''])[0]
if re.fullmatch(r'[0-9a-f]{12}', sid) and (BASE / 'data' / 'shot' / f'{sid}.png').exists():
    img, url = f'{U}shot/{sid}.png', f'{url}?s={sid}'
meta = (f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n'
        f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="8BIT-HUB">\n'
        f'<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{img}">\n'
        f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{e(title)}">\n'
        f'<meta name="twitter:description" content="{e(desc)}">\n<meta name="twitter:image" content="{img}">')
page = re.sub(r'<title>.*?</title>(\s*<!--topog-->.*?<!--/topog-->)?', lambda _: meta, page, count=1, flags=re.S)
send(page)
