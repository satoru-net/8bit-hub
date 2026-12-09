#!/bin/bash
# キャッシュ バスター: emu の index.html の 部品 (?v=) を 中身の md5 に、ROM の 番号 (RV) を 今の 時刻に する
E=/var/www/sites/emu.satoru.net; cd $E
for f in acorn jsnes.min font8 asm fcjs chip howto fit en lang; do
  h=$(md5sum $f.js | cut -c1-8)
  if grep -q "src=\"$f.js?v=" index.html; then sed -i "s/src=\"$f.js?v=[0-9a-f]*\"/src=\"$f.js?v=$h\"/" index.html
  else sed -i "s/src=\"$f.js\"/src=\"$f.js?v=$h\"/" index.html; fi
done
sed -i "s/^const RV = '[0-9a-z]*';/const RV = '$(date +%s | tail -c 7)';/" index.html
grep -o 'src="[^"]*"' index.html; grep -o "^const RV = '[0-9]*'" index.html
