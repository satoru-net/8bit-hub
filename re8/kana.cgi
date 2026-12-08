#!/usr/bin/python3
# 音声入力 (chip.js の listen) で 聞きとった 漢字まじりの 文を ひらがなに する。/kana.json?text=… (200 文字まで)。basic の api.cgi の a=kana と 同じ やり方
import json, os, re, sys, unicodedata, urllib.parse
q = {k: v[0] for k, v in urllib.parse.parse_qs(os.environ.get('QUERY_STRING', '')).items()}
text = unicodedata.normalize('NFKC', q.get('text', ''))[:200]
try:
    import pykakasi
    kana = ''.join(x['hira'] if re.search(r'[㐀-鿿々]', x['orig']) else x['orig'] for x in pykakasi.kakasi().convert(text))
except Exception:
    kana = text
b = json.dumps({'kana': kana}, ensure_ascii=False).encode()
sys.stdout.buffer.write(b'Status: 200 OK\r\nContent-Type: application/json; charset=utf-8\r\nCache-Control: no-store\r\nContent-Length: ' + str(len(b)).encode() + b'\r\n\r\n' + b)
