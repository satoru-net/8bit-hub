# Annalog 日本語版 (非公式)

Matthew D. Steele 氏の Annalog (GPL v3, https://github.com/mdsteele/annalog) を 日本語に した 改造版です。
元の 作者とは 関係の ない、非公式の 訳です。この 版も GPL v3 です (LICENSE を 見て ください)。

変えた ところ:
- `ja/text0.txt` `ja/text1.txt` `ja/text2.txt`: セリフの 訳 (495 個)。`ja/GLOSSARY.md` は 訳の きまり。
- `build/kana.py` `build/ja_setup.py` `build/misaki8.json`: かなの タイルを 作る。字形は 美咲フォント (門真なむ氏) の 8x8。
- `build/text2asm.py`: 訳を 読みこむ。$80-$bf を かな、$c0-$fc と $01-$1d を 2 文字の 組に。
- `src/text.asm` `src/window.asm` `src/nmi.asm` `src/mmc3.inc` `src/chr.asm` `src/linker.cfg`: わくの 中だけ CHR08 を かなの バンクに 切りかえる。
- 英小文字の 場所を カタカナに 使ったので、プログラムの 中の 英語は 大文字に した。
- `build/ja_epilogue.py`: エンディングと スタッフの 画面の 訳。`src/epilogue_ja.asm` `src/staff_ja.inc` と かなの タイルを 作る。
- `build/ja_check.py`: 組み立てた ROM の 文が 訳と 合うか 調べる。

組み立て: cc65 を 入れて `python3 build/ja_setup.py && make && python3 build/ja_check.py`
