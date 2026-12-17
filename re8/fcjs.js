// 8BIT-HUB の コンパイラの 入り口 (前と 同じ 使いかた): fcjs.build(ソース, { acorn, asm, font, opening }) → { rom, asm, vars, code, music }
//   中身は JS_to_6502 (js_to_6502.js、コア) と プラグイン 8bithub (js_to_6502-8bithub.js、8BIT-HUB だけの 命令と 拡張音源)。2026-12-17 に 分けた
//   ブラウザでは js_to_6502.js → js_to_6502-8bithub.js → fcjs.js の 順に 読む。node では require で 読む
//   plugins を わたせば それを 使う (plugins: [] で コアだけ)。わたさなければ 8bithub を 使う
(function (root) {
  'use strict';
  const node = typeof module !== 'undefined' && typeof require === 'function';
  const core = root.JS_to_6502 || (node ? require('./js_to_6502.js') : null);
  const hub8 = root.JS_to_6502_8bithub || (node ? require('./js_to_6502-8bithub.js') : null);
  if (!core || !hub8) throw new Error('fcjs.js の 前に js_to_6502.js と js_to_6502-8bithub.js を 読みます');
  core.register(hub8);
  function build(src, env) { env = env || {}; return core.build(src, Object.assign({}, env, { plugins: env.plugins || [hub8] })); }
  root.fcjs = { build };
  if (typeof module !== 'undefined') module.exports = { build };
})(typeof self !== 'undefined' ? self : this);
