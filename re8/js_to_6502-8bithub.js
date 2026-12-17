// JS_to_6502 の プラグイン 8bithub: 8BIT-HUB だけの 命令と 拡張音源。
//   ゲーム機の あいて いる 番地 $4018〜$401E で ページの 側 (8BIT-HUB の chip.js・midi.js) と 話す。ふつうの エミュレータでは 何も おきない
//   うた (sing.*)・読み上げ (talk.*)・声を 聞く (listen)・ずんだもん (zunda)・タッチと かたむき (touch.*・tilt.*)・保存 (keep.*)・ふるえる (rumble)・MIDI (sound.midi・sound.inst)
//   拡張音源 (sound.chip と bgm の 4 つめから 先の パート): ROM は mapper 0 / 3 の まま。音の 番地は 8BIT-HUB の ページが 横取りして 鳴らす
//   つかいかた: JS_to_6502.build(ソース, { acorn, asm, font, plugins: [JS_to_6502_8bithub] })
(function (root) {
  'use strict';
  // 拡張音源 (カセットの 中の 音の 部品): sound.chip("n163" | "vrc6" | "vrc7" | "none")。書かなければ n163
  const XCH = { n163: 4, vrc6: 3, vrc7: 6, fds: 1, none: 0 }, XID = { n163: 0, vrc6: 2, vrc7: 3, none: 4, fds: 5 };
  const chunk = (nm, a) => { const o = []; for (let k = 0; k < a.length; k += 16) o.push((k ? '' : nm + ':') + ' .byte ' + a.slice(k, k + 16).join(',')); return o; };
  // 命令ごとの 6502 (コアの call から 呼ばれる)。c は コアの 道具、n は 呼び出しの ノード、a は ( ) の 中、f は なまえ
  function call(c, n, a, f) {
    const { E, L, label, ev, lit, err, isStr } = c, chips = c.my.chips;
    const dev = (k, x) => { ev(x); E('LDA R0'); E('STA $4018'); E('LDA R0+1'); E('STA $4019'); E('LDA #' + k); E('STA $401C'); };   // 部品の 命令 k に 式 x を わたす
    const kname = x => { const b = [...new TextEncoder().encode(x.value)]; if (!b.length || b.length > 32) err(n, '保存の なまえは 1〜32 バイトです'); const id = c.bytes(b); E('LDA #<U' + id); E('STA $4018'); E('LDA #>U' + id); E('STA $4019'); E('LDA #19'); E('STA $401C'); };
    switch (f) {
      // MIDI 音源 (仮想の 部品、midi.js): sound.midi(1) で 曲を 楽器の 録音で 鳴らす、0 で レトロ。sound.inst(パート 0〜2, GM の 番号 1〜128)
      case 'sound.midi': if (a.length !== 1) err(n, 'sound.midi(1) か sound.midi(0) と 書きます'); return dev(23, a[0]);
      case 'sound.inst': if (a.length !== 2) err(n, 'sound.inst(パート, 楽器の 番号) と 書きます (パート 0〜8、番号 1〜128。3〜8 は sound.chip("vrc7") の 拡張音源の パート)'); return dev(24, { type: 'BinaryExpression', operator: '+', left: { type: 'BinaryExpression', operator: '*', left: a[0], right: { type: 'Literal', value: 256 }, loc: n.loc }, right: a[1], loc: n.loc });
      case 'sound.chip': { if (a.length !== 1 || a[0].type !== 'Literal' || !(a[0].value in XID)) err(n, 'sound.chip("n163") の ように 書きます (n163・vrc6・vrc7・fds・none)'); c.my.xused = true; E('JSR MSTOP'); E('LDA #' + XID[a[0].value]); E('STA MCHIP'); return E('JSR XINIT'); }
      // うた チップ (仮想の 部品): $4018・$4019 に 歌の 文字列の 番地、$401A に 命令 (1 よみこむ・2 うたう・3 やめる)。$401A を 読むと 0 なし・1 じゅんび・2 うたえる・3 うたって いる
      // 声は ページの 側 (BASIC-HUB と 同じ utau.js、つくよみちゃん) が つくる。ゲーム機の 中の プログラムは 番地に 書くだけ
      case 'sing.load': { if (a.length !== 1 || a[0].type !== 'Literal' || typeof a[0].value !== 'string') err(n, 'sing.load("歌詞つきの MML") と 書きます'); const id = c.text(a[0].value);
        E('LDA #<U' + id); E('STA $4018'); E('LDA #>U' + id); E('STA $4019'); E('LDA #1'); E('STA $401A'); return; }
      case 'sing.go': E('LDA #2'); return E('STA $401A');
      case 'sing.stop': E('LDA #3'); return E('STA $401A');
      case 'sing.state': E('LDA $401A'); E('STA R0'); E('LDA #0'); E('STA R0+1'); return;
      // 読み上げ (ずんだもん): $401B に 1 で しゃべる、3 で やめる。読むと しゃべって いる あいだ 1
      case 'talk': { if (a.length < 1 || a.length > 4 || a[0].type !== 'Literal' || typeof a[0].value !== 'string') err(n, 'talk("ことば", 速さ, 高さ, 音量) と 書きます (速さ・高さ・音量は 省ける)'); const id = c.text(a[0].value);
        [12, 13, 17].forEach((c, k) => { if (a[k + 1]) dev(c, a[k + 1]); });   // 速さ 1〜30・高さ 0〜20・音量 0〜10 (どれも 10 が ふつう。この talk だけに きく)
        E('LDA #<U' + id); E('STA $4018'); E('LDA #>U' + id); E('STA $4019'); E('LDA #1'); E('STA $401B'); return; }
      case 'talk.stop': E('LDA #3'); return E('STA $401B');
      case 'talk.state': E('LDA $401B'); E('STA R0'); E('LDA #0'); E('STA R0+1'); return;
      case 'talk.wait': { const l = L(); label(l); E('JSR VSYNC'); E('LDA $401B'); E('BNE ' + l); return; }
      // タッチ・保存・ふるえる: $401C に 命令、答えは $401D・$401E
      case 'touch.x': case 'touch.y': case 'touch.down': case 'touch.count': case 'touch.right': case 'tilt.x': case 'tilt.y': { if (a.length) err(n, f + '() と 書きます'); E('LDA #' + { 'touch.x': 1, 'touch.y': 2, 'touch.down': 3, 'touch.count': 4, 'tilt.x': 14, 'tilt.y': 15, 'touch.right': 16 }[f]); E('STA $401C'); E('LDA $401D'); E('STA R0'); E('LDA $401E'); E('STA R0+1'); return; }
      // 画面の 固定: touch.lock(0 しない・1 1 人用・2 2 人用 左右)。touch.lock() で いまの 固定 (✕ を おすと 0)
      case 'touch.lock': { if (a.length > 1) err(n, 'touch.lock(0〜2) か touch.lock() と 書きます'); if (a.length) return dev(25, a[0]); E('LDA #26'); E('STA $401C'); E('LDA $401D'); E('STA R0'); E('LDA $401E'); E('STA R0+1'); return; }
      // 左・右 半分の 指: touch.ly()・touch.ry() は y (0〜239、なければ -1)、touch.ltap()・touch.rtap() は さわった 回数
      case 'net.on': { if (a.length) err(n, 'net.on() と 書きます'); const no = L(), dn = L();   // 2P ネット対戦中なら 1、ふだん・ほかの 機械では 0 (しるし $4E・$B0 を たしかめる)
        E('LDA #31'); E('STA $401C'); E('LDA $401D'); E('CMP #$4E'); E('BNE ' + no); E('LDA $401E'); E('AND #$FE'); E('CMP #$B0'); E('BNE ' + no); E('LDA $401E'); E('AND #1'); E('JMP ' + dn); label(no); E('LDA #0'); label(dn); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
      case 'touch.ly': case 'touch.ry': case 'touch.ltap': case 'touch.rtap': { if (a.length) err(n, f + '() と 書きます'); E('LDA #' + { 'touch.ly': 27, 'touch.ry': 28, 'touch.ltap': 29, 'touch.rtap': 30 }[f]); E('STA $401C'); E('LDA $401D'); E('STA R0'); E('LDA $401E'); E('STA R0+1'); return; }
      case 'keep.load': { if (a.length !== 1) err(n, 'keep.load(番号) か keep.load("なまえ") と 書きます'); if (isStr(a[0])) { kname(a[0]); E('LDA #20'); E('STA $401C'); E('LDA $401D'); E('STA R0'); E('LDA $401E'); E('STA R0+1'); return; } ev(a[0]); E('LDA R0'); E('STA $4018'); E('LDA R0+1'); E('STA $4019'); E('LDA #5'); E('STA $401C'); E('LDA $401D'); E('STA R0'); E('LDA $401E'); E('STA R0+1'); return; }
      case 'keep.save': { if (a.length !== 2) err(n, 'keep.save(番号, 数) か keep.save("なまえ", 数) と 書きます'); if (isStr(a[0])) { kname(a[0]); dev(21, a[1]); return; } ev(a[0]); E('LDA R0'); E('STA $4018'); E('LDA R0+1'); E('STA $4019'); E('LDA #7'); E('STA $401C'); ev(a[1]); E('LDA R0'); E('STA $4018'); E('LDA R0+1'); E('STA $4019'); E('LDA #6'); return E('STA $401C'); }
      // 声を 聞く (LISTEN$ と 同じ): listen("はい,いいえ") → 1 か 2、わからなければ 0。聞きおわるまで まつ
      case 'listen': { if (a.length < 1 || a.length > 2 || a[0].type !== 'Literal' || typeof a[0].value !== 'string') err(n, 'listen("はい,いいえ", 秒) と 書きます (秒は 省ける)'); if (a[1]) dev(18, a[1]); const id = c.text(a[0].value), l = L(), l2 = L();
        E('LDA #<U' + id); E('STA $4018'); E('LDA #>U' + id); E('STA $4019'); E('LDA #9'); E('STA $401C'); label(l); E('JSR VSYNC'); E('LDA #10'); E('STA $401C'); E('LDA $401D'); E('BEQ ' + l); E('CMP #255'); E('BNE ' + l2); E('LDA #0'); label(l2); E('STA R0'); E('LDA #0'); E('STA R0+1'); return; }
      // ずんだもん: zunda(0) 出さない・zunda(1) 声の ときだけ (はじめ)・zunda(2) いつも
      case 'zunda': { if (a.length !== 1) err(n, 'zunda(0〜2) と 書きます'); ev(a[0]); E('LDA R0'); E('STA $4018'); E('LDA #0'); E('STA $4019'); E('LDA #11'); return E('STA $401C'); }
      case 'rumble': { if (a.length > 1) err(n, 'rumble(コマ数) と 書きます'); if (a.length) ev(a[0]); else lit(10); E('LDA R0'); E('STA $4018'); E('LDA R0+1'); E('STA $4019'); E('LDA #8'); return E('STA $401C'); }

    }
  }
  const calls = {}; ['sound.midi', 'sound.inst', 'sound.chip', 'sing.load', 'sing.go', 'sing.stop', 'sing.state', 'talk', 'talk.stop', 'talk.state', 'talk.wait', 'touch.x', 'touch.y', 'touch.down', 'touch.count', 'touch.right', 'tilt.x', 'tilt.y', 'touch.lock', 'touch.ly', 'touch.ry', 'touch.ltap', 'touch.rtap', 'keep.load', 'keep.save', 'listen', 'zunda', 'rumble', 'net.on'].forEach(k => { calls[k] = call; });
  // 拡張音源の ドライバ。使う 部品の 分だけ 入れる。MCHIP: 0 n163・2 vrc6・3 vrc7・4 none
  function kernel(c, X0) {
    if (!c.my.xused) return X0.concat('XINIT: RTS');
    const chips = c.my.chips, X = [];
    const A = (lab, ...ls) => [lab + ': ' + ls[0], ...ls.slice(1).map(x => '  ' + x)], hz = k => 440 * Math.pow(2, (k - 57) / 12), K96 = f => Array.from({ length: 96 }, (_, k) => f(k));
    // MCHIP ごとに 行き先を えらぶ。その 部品の チャンネル数より 上の パートは 鳴らさない
    const ROUTE = [[0, 4, 'N6'], [2, 3, 'V6'], [3, 6, 'V7'], [5, 1, 'FD']];
    const go = (lb, sfx, nn) => { ROUTE.forEach(([id, ch, pre], k) => X.push(...A(lb + k, 'LDA MCHIP', 'CMP #' + id, 'BNE ' + lb + (k + 1), 'CPY #' + (3 + ch), 'BCS ' + lb + 'Z', 'JMP ' + pre + sfx))); X.push(lb + ROUTE.length + ': ' + nn, lb + 'Z: ' + nn); };
    X.push('MSX: JMP MSX0', 'XOFF: JMP XOFF0'); go('MSX', 'NOTE', 'JMP MSND'); go('XOFF', 'OFF', 'RTS');
    const all = (lb, sfx) => { X.push(lb + ': LDA MCHIP'); ROUTE.forEach(([id, ch, pre], k) => X.push(...A(lb + k, 'CMP #' + id, 'BNE ' + lb + (k + 1), 'JMP ' + pre + sfx))); X.push(lb + ROUTE.length + ': RTS'); };
    all('XSTOP', 'STOP');
    // 拡張音源を 使う と 仮想チップに 知らせる ($401C に 22)。これを 書いた ROM だけ、ページが 拡張音源の 番地を 横取りする
    X.push('XINIT: LDA #22', '  STA $401C'); all('XINITB', 'INIT');
    X.push('V6INIT: RTS');
    // ディスク音源 (FDS): 1 チャンネル。64 こ (6 ビット) の 波の 形を 書いて 鳴らす。@0 なめらか @1 矩形波 @2 のこぎり波 @3 三角波
    if (chips.has('fds')) {
      const ff = K96(k => Math.min(4095, Math.round(hz(k) * 4194304 / 1789773)));
      const fw = [k => Math.round(31.5 + 31.5 * (0.7 * Math.sin(k / 64 * Math.PI * 2) + 0.3 * Math.sin(k / 64 * Math.PI * 4))), k => k < 32 ? 63 : 0, k => k, k => k < 32 ? k * 2 : 127 - k * 2];
      X.push(...chunk('FFL', ff.map(v => v & 255)), ...chunk('FFH', ff.map(v => v >> 8)), ...chunk('FWAVE', [].concat(...fw.map(f => Array.from({ length: 64 }, (_, k) => Math.max(0, Math.min(63, f(k))))))));
      X.push(...A('FDNOTE', 'LDA MWAV,Y', 'AND #3', 'CMP FLASTW', 'BEQ FN1', 'STA FLASTW', 'STX MT2', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'TAX', 'LDA #$80', 'STA $4089', 'LDA #0', 'STA FT0'),
        ...A('FW1', 'LDA FWAVE,X', 'STX FT1', 'LDX FT0', 'STA $4040,X', 'LDX FT1', 'INX', 'INC FT0', 'LDA FT0', 'CMP #64', 'BNE FW1', 'LDA #0', 'STA $4089', 'LDX MT2'),
        ...A('FN1', 'LDA MVOL,Y', 'ASL A', 'ORA #$80', 'STA $4080', 'LDA FFL,X', 'STA $4082', 'LDA FFH,X', 'STA $4083', 'JMP MSND'),
        ...A('FDOFF', 'LDA #$80', 'STA $4080', 'RTS'), 'FDSTOP: JMP FDOFF',
        ...A('FDINIT', 'LDA #$83', 'STA $4023', 'LDA #$80', 'STA $4087', 'STA $4080', 'LDA #$FF', 'STA FLASTW', 'RTS'));
    } else X.push('FDNOTE: JMP MSND', 'FDOFF: RTS', 'FDSTOP: RTS', 'FDINIT: RTS');
    // N163: 4 チャンネル (4〜7 番)、波は 32 こ。@0 矩形波 50% @1 25% @2 12.5% @3 三角波
    if (chips.has('n163')) {
      const nf = K96(k => Math.min(262143, Math.round(hz(k) * 15 * 65536 * 4 * 32 / 1789773)));
      const w = [].concat(Array.from({ length: 32 }, (_, k) => k < 16 ? 15 : 0), Array.from({ length: 32 }, (_, k) => k < 8 ? 15 : 0), Array.from({ length: 32 }, (_, k) => k < 4 ? 15 : 0), Array.from({ length: 32 }, (_, k) => k < 16 ? k : 31 - k));
      X.push(...chunk('NFL', nf.map(v => v & 255)), ...chunk('NFM', nf.map(v => v >> 8 & 255)), ...chunk('NFH', nf.map(v => v >> 16 | 0xE0)), ...chunk('NWAVE', Array.from({ length: 64 }, (_, k) => w[k * 2] | w[k * 2 + 1] << 4)));
      X.push(...A('N6NOTE', 'TYA', 'ASL A', 'ASL A', 'ASL A', 'CLC', 'ADC #$C8', 'STA $F800', 'LDA NFL,X', 'STA $4800', 'LDA #0', 'STA $4800', 'LDA NFM,X', 'STA $4800', 'LDA #0', 'STA $4800',
        'LDA NFH,X', 'STA $4800', 'LDA #0', 'STA $4800', 'LDA MWAV,Y', 'AND #3', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'STA $4800', 'LDA MVOL,Y', 'ORA #$30', 'STA $4800', 'JMP MSND'),
        ...A('N6OFF', 'TYA', 'ASL A', 'ASL A', 'ASL A', 'CLC', 'ADC #$4F', 'STA $F800', 'LDA #$30', 'STA $4800', 'RTS'),
        ...A('N6STOP', 'LDY #6'), ...A('N6SL', 'JSR N6OFF', 'DEY', 'CPY #3', 'BCS N6SL', 'RTS'),
        ...A('N6INIT', 'LDA #$80', 'STA $F800', 'LDX #0'), ...A('NI1', 'LDA NWAVE,X', 'STA $4800', 'INX', 'CPX #64', 'BNE NI1', 'LDA #$7F', 'STA $F800', 'LDA #$30', 'STA $4800', 'RTS'));
    } else X.push('N6NOTE: JMP MSND', 'N6OFF: RTS', 'N6STOP: RTS', 'N6INIT: RTS');
    // VRC6: 矩形波 2 (8 段の 幅) と のこぎり波 1。@0 50% @1 25% @2 12.5% @3 6.25% @4〜@7 は 3/16〜7/16
    if (chips.has('vrc6')) {
      const pp = K96(k => Math.max(0, Math.min(4095, Math.round(1789773 / (16 * hz(k))) - 1))), sp = K96(k => Math.max(0, Math.min(4095, Math.round(1789773 / (14 * hz(k))) - 1)));
      X.push(...chunk('V6L', pp.map(v => v & 255)), ...chunk('V6H', pp.map(v => v >> 8 | 0x80)), ...chunk('S6L', sp.map(v => v & 255)), ...chunk('S6H', sp.map(v => v >> 8 | 0x80)),
        'V6D: .byte ' + [7, 3, 1, 0, 2, 4, 5, 6, 7, 7, 7, 7, 7, 7, 7, 7].map(d => d << 4).join(','), 'V6R: .byte ' + Array.from({ length: 16 }, (_, v) => Math.round(v * 42 / 15)).join(','));
      X.push(...A('V6NOTE', 'LDX MWAV,Y', 'LDA V6D,X', 'ORA MVOL,Y', 'LDX MT0', 'CPY #4', 'BEQ V6P2', 'CPY #5', 'BEQ V6S', 'STA $9000', 'LDA V6L,X', 'STA $9001', 'LDA V6H,X', 'STA $9002', 'JMP MSND'),
        ...A('V6P2', 'STA $A000', 'LDA V6L,X', 'STA $A001', 'LDA V6H,X', 'STA $A002', 'JMP MSND'),
        ...A('V6S', 'LDX MVOL,Y', 'LDA V6R,X', 'STA $B000', 'LDX MT0', 'LDA S6L,X', 'STA $B001', 'LDA S6H,X', 'STA $B002', 'JMP MSND'),
        ...A('V6OFF', 'LDA #0', 'CPY #4', 'BEQ VO2', 'CPY #5', 'BEQ VO3', 'STA $9002', 'RTS'), 'VO2: STA $A002', '  RTS', 'VO3: STA $B002', '  RTS',
        ...A('V6STOP', 'LDA #0', 'STA $9002', 'STA $A002', 'STA $B002', 'RTS'));
    } else X.push('V6NOTE: JMP MSND', 'V6OFF: RTS', 'V6STOP: RTS');
    // VRC7: FM 6 チャンネル。@0 は 自前の 音色、@1〜@15 は 部品の 中の 音色
    if (chips.has('vrc7')) {
      const blk = K96(k => { const f = hz(k); for (let b = 0; b < 8; b++) { const fn = Math.round(f * Math.pow(2, 19 - b) / 49716); if (fn < 512) return [b, fn]; } return [7, 511]; });
      X.push(...chunk('V7F', blk.map(([b, f]) => f & 255)), ...chunk('V7B', blk.map(([b, f]) => 0x10 | b << 1 | f >> 8)), 'V7C: .byte $21,$21,$14,$03,$F2,$F3,$24,$26');
      const W = (reg, ...v) => ['TYA', 'CLC', 'ADC #' + (reg - 3), 'STA $9010', ...v, 'STA $9030'];
      X.push(...A('V7NOTE', 'STX MNOTE,Y', ...W(0x20, 'LDA #0'), ...W(0x10, 'LDA V7F,X'), 'LDA MWAV,Y', 'ASL A', 'ASL A', 'ASL A', 'ASL A', 'STA MT2', ...W(0x30, 'LDA MVOL,Y', 'EOR #$0F', 'ORA MT2'), ...W(0x20, 'LDA V7B,X'), 'JMP MSND'),
        ...A('V7OFF', 'TXA', 'PHA', 'LDX MNOTE,Y', ...W(0x20, 'LDA V7B,X', 'AND #$EF'), 'PLA', 'TAX', 'RTS'),
        ...A('V7STOP', 'LDX #5'), ...A('V7SL', 'TXA', 'CLC', 'ADC #$20', 'STA $9010', 'LDA #0', 'STA $9030', 'DEX', 'BPL V7SL', 'RTS'),
        ...A('V7INIT', 'LDX #0'), ...A('V7IL', 'STX $9010', 'LDA V7C,X', 'STA $9030', 'INX', 'CPX #8', 'BNE V7IL', 'RTS'));
    } else X.push('V7NOTE: JMP MSND', 'V7OFF: RTS', 'V7STOP: RTS', 'V7INIT: RTS');
    return X;
  }
  const plugin = {
    name: '8bithub', calls, kernel,
    // ソースの sound.chip("…") を 先に 読んで、使う 部品と パートの 数を きめる
    setup(c) { const chips = new Set(); for (const m of c.src.matchAll(/sound\.chip\(\s*["'](\w+)["']/g)) if (m[1] in XCH) chips.add(m[1]);
      if (!chips.size) chips.add('n163'); c.my.chips = chips; c.my.xused = false; c.my.XMAX = Math.max(...[...chips].map(k => XCH[k])); },
    // n163 で ない 部品だけなら、はじめに MCHIP を その 部品に する
    main(c) { const chips = c.my.chips; if (!chips.has('n163')) { c.E('LDA #' + XID[[...chips][0]]); c.E('STA MCHIP'); } },
    ntop: (c, t) => c.my.xused ? 2 + c.my.XMAX : t,
    // bgm の 4 つめから 先の パート (拡張音源)
    bgm: {
      max: c => 3 + c.my.XMAX,
      msg: c => 'bgm は 1〜' + (3 + c.my.XMAX) + ' パートです (4 つめから 先は 拡張音源。sound.chip で えらぶ)',
      start: c => { c.my.xused = true; c.E('JSR XINIT'); },
      part: (c, i) => { c.E('LDA #0'); c.E('STA MWAV+' + i); }
    }
  };
  root.JS_to_6502_8bithub = plugin;
  if (root.JS_to_6502 && root.JS_to_6502.register) root.JS_to_6502.register(plugin);
  if (typeof module !== 'undefined') module.exports = plugin;
})(typeof self !== 'undefined' ? self : this);
