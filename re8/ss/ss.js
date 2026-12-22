/* サムネの 動く 見本: カーソルを あてた (キーボードで えらんだ・指で ふれた) ゲームだけ 動かし、はなれたら もとの 1 枚に もどす。
   /ss/list.json の c = { id: [版, 出だしの ミリ秒, 全体の ミリ秒] }。 <id>_a.webp = 軽い 出だし (見えて いる ゲームの ぶんを 先に 読んで おき、すぐ 再生。1 回だけ)、
   <id>_b.webp = 続き (あててから 読む。続き + 出だし の くり返し なので つなぎ目が ない)。間に あわない ときは 出だしの 最後の コマで 待つ。
   n = 止まった 画面 <id>_1.png〜 の 枚数 (c が ない ゲームは これを 順番に 見せる)。「動きを へらす」設定の 人には 動かさない (2026-12-22) */
(function () {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches || !window.fetch) return;
  var S = document.currentScript, SEL = S.dataset.sel, DIR = S.dataset.dir || '/ss/', STEP = 900, D, cur = null, off = 0, got = {}, wait = [], busy = 0;
  function idOf(c) { return (c.dataset.ss || c.dataset.rom).split('/').pop().replace(/\.nes$/, ''); }
  function cardOf(t) { var c = t && t.closest && t.closest('[data-rom],[data-ss]'), im = c && c.querySelector('img'); return im && im.matches(SEL) ? { c: c, im: im, id: idOf(c), t: [], u: [] } : null; }
  function get(id, part) { var k = id + part; return got[k] || (got[k] = fetch(DIR + k + '.webp?v=' + D.c[id][0]).then(function (r) { if (!r.ok) throw 0; return r.blob(); }).catch(function (e) { delete got[k]; throw e; })); }
  /* 先読み: 見えて いる ゲームの 出だしだけ、3 つずつ */
  function pump() { while (busy < 3 && wait.length) { busy++; var f = function () { busy--; pump(); }; get(wait.shift(), '_a').then(f, f); } }
  var con = navigator.connection, seen = new WeakSet(), last = null, io = window.IntersectionObserver && !(con && con.saveData) && new IntersectionObserver(function (es) { es.forEach(function (e) {
    if (!e.isIntersecting) return; io.unobserve(e.target); var id = idOf(e.target.closest('[data-rom],[data-ss]')); if (D.c[id] && !got[id + '_a']) wait.push(id); }); pump(); });
  function scan() { if (io && !document.hidden) document.querySelectorAll(SEL).forEach(function (im) { if (!seen.has(im)) { seen.add(im); io.observe(im); } }); }
  function later(x, f, ms) { x.t.push(setTimeout(f, ms)); }
  /* 8BIT-HUB: 「タップで スタート」の 前に 画面で デモを 流す。止まった 絵 → 動く 見本 (全部の 場面) → 止まった 画面 → くり返し。
     ページの tapShow・pickGame が RE8DEMO(id か null) を よぶ。始まったら (#tapgo が かくれたら) 止まる */
  var go = document.getElementById('tapgo');
  if (go && !S.dataset.dir) { var run = 0, box = null, ro = null;
    var end = function () { run++; if (ro) { ro.disconnect(); ro = null; } if (box) { box.remove(); box = null; } go.classList.remove('demo'); };
    window.RE8DEMO = function (id) { window.RE8WANT = id; end(); if (!id || !D || go.hidden) return; var c = D.c[id], n = D.n[id] || 0; if (!c && !n) return;
      var me = run, url = '', old = '', nap = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
      box = document.createElement('img'); box.alt = ''; box.className = 'demo'; box.hidden = true; go.appendChild(box);
      var fit = function () { if (!box) return; var v = document.getElementById('cv'), q = getComputedStyle(v), f = function (k) { return parseFloat(q['border' + k + 'Width']) || 0; };
        Object.assign(box.style, { left: f('Left') + 'px', top: f('Top') + 'px', width: v.offsetWidth - f('Left') - f('Right') + 'px', height: v.offsetHeight - f('Top') - f('Bottom') + 'px' }); };
      ro = new ResizeObserver(fit); ro.observe(document.getElementById('cv'));
      var set = function (src, blob) { return new Promise(function (r) { var p = new Image(); p.onload = p.onerror = function (e) { if (run === me && e.type === 'load') { fit(); old = url; url = blob ? src : ''; box.src = src; box.hidden = false; if (old) URL.revokeObjectURL(old); } r(); }; p.src = src; }); };
      var blob = function (part) { return get(id, part).then(function (b) { return run === me && set(URL.createObjectURL(b), true); }); };
      go.classList.add('demo');
      (async function () { if (c) { get(id, '_a').catch(function () {}); get(id, '_b').catch(function () {}); } await nap(1600);
        while (run === me) {
          if (document.hidden) { await nap(1000); continue; }
          try { if (c) { await blob('_a'); var t = performance.now() + c[1]; await get(id, '_b'); await nap(Math.max(0, t - performance.now() - 15)); if (run !== me) break; await blob('_b'); await nap(c[2] - c[1]); } } catch (e) { if (!n) break; }
          for (var k = 1; k <= n && run === me; k++) { await set(DIR + id + '_' + k + '.png?v=' + D.v); await nap(1500); }
          if (run === me) { box.hidden = true; await nap(1600); }
        } if (url) URL.revokeObjectURL(url); })(); };
    new MutationObserver(function () { if (go.hidden) { window.RE8WANT = null; end(); } }).observe(go, { attributes: true, attributeFilter: ['hidden'] }); }
  /* はなれたら: 動いて いる 絵の 上に もとの 絵を ゆっくり うかび上がらせてから 入れかえる */
  function stop() { clearTimeout(off); last = null; var x = cur; if (!x) return; cur = null; x.t.forEach(clearTimeout); var im = x.im, o = null, done = false;
    x.end = function () { if (done) return; done = true; if (im._ssx === x) { im.src = x.base; delete im.dataset.base; im._ssx = null; } if (o) requestAnimationFrame(function () { o.remove(); }); x.u.forEach(function (u) { URL.revokeObjectURL(u); }); };
    if (im.getAttribute('src') === x.base || !im.isConnected || !im.animate) return x.end();
    o = im.cloneNode(); o.removeAttribute('loading'); o.removeAttribute('data-base'); o.setAttribute('aria-hidden', 'true'); seen.add(o); o.src = x.base;
    var p = im.offsetParent, r = im.parentNode; if (p !== r) { o = null; return x.end(); }
    Object.assign(o.style, { position: 'absolute', left: im.offsetLeft + 'px', top: im.offsetTop + 'px', width: im.offsetWidth + 'px', height: im.offsetHeight + 'px', margin: 0, boxSizing: 'border-box', pointerEvents: 'none' });
    im.after(o); var a = o.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 900, easing: 'ease-in-out', fill: 'both' }); a.onfinish = a.oncancel = x.end; }
  /* 毎回 新しい URL に する = いつも 最初の コマから 始まる */
  function put(x, blob, then) { if (cur !== x) return; var u = URL.createObjectURL(blob), p = new Image(); x.u.push(u); p.onload = function () { if (cur !== x) return; x.im.src = u; if (then) then(); }; p.src = u; }
  function clip(x) { var ms = D.c[x.id][1];
    get(x.id, '_a').then(function (a) { put(x, a, function () { var end = performance.now() + ms;
      get(x.id, '_b').then(function (b) { if (cur === x) later(x, function () { put(x, b); }, Math.max(0, end - performance.now() - 15)); }).catch(function () {}); }); }).catch(function () {}); }
  function still(x, n) { var k = 0, f = function () { k = (k + 1) % (n + 1); var u = k ? DIR + x.id + '_' + k + '.png?v=' + D.v : x.base, p = new Image(); p.onload = function () { if (cur !== x) return; x.im.src = u; later(x, f, STEP); }; p.src = u; }; f(); }
  function play(t) { last = t; var x = cardOf(t); if (!D || (x && cur && x.c === cur.c)) { clearTimeout(off); return; } stop(); last = t; if (!x) return;
    var n = D.n[x.id] || 0, c = D.c[x.id]; if (!n && !c) return; if (x.im._ssx) x.im._ssx.end(); x.base = x.im.dataset.base = x.im.getAttribute('src'); x.im._ssx = x; cur = x; later(x, function () { c ? clip(x) : still(x, n); }, 30); }
  document.addEventListener('pointerover', function (e) { if (e.pointerType !== 'touch') play(e.target); });
  document.documentElement.addEventListener('pointerleave', function (e) { if (e.pointerType !== 'touch') stop(); });
  document.addEventListener('focusin', function (e) { if (e.target.matches(':focus-visible')) play(e.target); });
  document.addEventListener('focusout', stop);
  document.addEventListener('touchstart', function (e) { play(e.target); }, { passive: true });
  ['touchend', 'touchcancel'].forEach(function (k) { document.addEventListener(k, function () { clearTimeout(off); off = setTimeout(stop, 3000); }, { passive: true }); });
  fetch(DIR + 'list.json', { cache: 'no-cache' }).then(function (r) { return r.json(); }).then(function (d) { d.c = d.c || {}; D = d; if (last) play(last); if (window.RE8DEMO && window.RE8WANT) RE8DEMO(window.RE8WANT); setTimeout(scan, 300); setInterval(scan, 1500); }).catch(function () {});
})();
