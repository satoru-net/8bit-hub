#!/usr/bin/python3
# RE-8 (実験): emu.satoru.net/run/ID の ページ。index.html に、その ゲームの 名前・説明・カードの 絵 (card/ID.png) を 入れて 返す
# (X や LINE などの カードは JavaScript を 動かさないので、サーバーで 入れる。ゲームの 一覧は pub/list.json = 同意を 得た ものだけ)
import html, json, os, re, sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
U = 'https://emu.satoru.net/'


def send(body, status='200 OK'):
    b = body.encode()
    sys.stdout.buffer.write(f'Status: {status}\r\nContent-Type: text/html; charset=utf-8\r\nCache-Control: no-cache\r\n'
                            f'Content-Length: {len(b)}\r\n\r\n'.encode() + b)


page = (BASE / 'index.html').read_text(encoding='utf-8')
uri = os.environ.get('DOCUMENT_URI') or os.environ.get('REQUEST_URI', '')
m = re.search(r'/run/([A-Za-z0-9_.-]{1,40})$', uri)
gid = m.group(1) if m else ''
# 公開して いる ゲーム (作者の 同意を 得た もの) は pub/list.json に ある。ほかは 名前を 出さない
try:
    PUBL = json.loads((BASE / 'pub' / 'list.json').read_text(encoding='utf-8'))
except Exception:
    PUBL = {}
b = re.search(r'data-rom="[^"]*/' + re.escape(gid) + r'\.nes"><img[^>]*><span>(.*?)</span>', PUBL.get('html', '')) if gid else None
if not b:
    send(page, '404 Not Found')
    sys.exit(0)
full = html.unescape(b.group(1))
name = full.split(' (')[0]
goal = PUBL.get('howto', {}).get(gid, {}).get('goal', '')
e = lambda x: html.escape(x, quote=True)
title = f'{name} | RE-8 (じっけん) | BASIC-HUB'
desc = goal or full
url = f'{U}run/{gid}'
card = BASE / 'card' / f'{gid}.png'
img = f'{U}card/{gid}.png?v={int(card.stat().st_mtime)}' if card.exists() else 'https://basic.satoru.net/og/default.png'
meta = (f'<title>{e(title)}</title>\n<meta name="description" content="{e(desc)}">\n'
        f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="BASIC-HUB">\n'
        f'<meta property="og:title" content="{e(title)}">\n<meta property="og:description" content="{e(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{img}">\n'
        f'<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
        f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{e(title)}">\n'
        f'<meta name="twitter:description" content="{e(desc)}">\n<meta name="twitter:image" content="{img}">')
page = re.sub(r'<title>.*?</title>', lambda _: meta, page, count=1, flags=re.S)
send(page)
