// 英語 / 日本語の 切りかえ。index.html の ゲーム一覧の 前で 読む (この 時点で 上の 部品は できて いる)
// 決め方: localStorage 're8-lang' → なければ DEF。DEF を 'ja' に すれば 日本語が デフォルトに もどる
// 日本語の 文字を そのまま 鍵に して、英語に おきかえる。あとから 出る 文字も MutationObserver で おきかえる
(() => {
  const DEF = 'en';   // いまだけ 英語が デフォルト (2026-12-09、持ち主の 指示)
  let L = DEF; try { L = localStorage.getItem('re8-lang') || DEF; } catch (_) {}
  window.LANG = L;
  const EN = window.EN_UI || {}, RX = window.EN_RX || [];
  Object.assign(EN, window.EN_GAMES || {});
  const T = s => { if (L !== 'en' || typeof s !== 'string') return s; const k = s.trim(); if (!k) return s;
    let v = EN[k]; if (v === undefined) { for (const [r, f] of RX) { const m = k.match(r); if (m) { v = f.replace(/\$(\d)/g, (_, i) => T(m[i])); break; } } }
    return v === undefined ? s : s.replace(k, v); };
  window.T = T;
  document.documentElement.lang = L;
  // 切りかえの ボタン (h1 の 右)
  const h1 = document.querySelector('.mast nav') || document.querySelector('h1');
  if (h1) { const b = document.createElement('button'); b.id = 'langb'; b.type = 'button'; b.textContent = L === 'en' ? '日本語' : 'English';
    b.onclick = () => { try { localStorage.setItem('re8-lang', L === 'en' ? 'ja' : 'en'); } catch (_) {} location.reload(); }; h1.appendChild(b); }
  if (L !== 'en') return;
  if (window.EN_TITLE) document.title = window.EN_TITLE;
  // まとまった 文 (中に code や a が ある もの) は data-en の HTML に 入れかえる。下の スクリプトが 動く 前 なので 部品の つなぎは こわれない
  document.querySelectorAll('[data-en]').forEach(e => { e.innerHTML = e.dataset.en; });
  const ATTR = ['placeholder', 'aria-label', 'title'];
  const fix = root => {
    if (root.nodeType === 3) { const v = T(root.nodeValue); if (v !== root.nodeValue) root.nodeValue = v; return; }
    if (root.nodeType !== 1 || root.closest('textarea, script, style, #src')) return;
    for (const a of ATTR) { const o = root.getAttribute(a); if (o) { const v = T(o); if (v !== o) root.setAttribute(a, v); } }
    const w = document.createTreeWalker(root, 5); let n; const list = [];
    while ((n = w.nextNode())) list.push(n);
    for (const x of list) { if (x === root) continue; if (x.nodeType === 3) { if (x.parentNode && x.parentNode.closest('textarea, script, style')) continue; const v = T(x.nodeValue); if (v !== x.nodeValue) x.nodeValue = v; }
      else for (const a of ATTR) { const o = x.getAttribute(a); if (o) { const v = T(o); if (v !== o) x.setAttribute(a, v); } } }
  };
  fix(document.body);
  new MutationObserver(ms => { for (const m of ms) {
    if (m.type === 'childList') m.addedNodes.forEach(fix);
    else if (m.type === 'characterData') fix(m.target);
    else if (m.type === 'attributes') { const o = m.target.getAttribute(m.attributeName); if (o) { const v = T(o); if (v !== o) m.target.setAttribute(m.attributeName, v); } }
  } }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTR });
  // confirm も 英語に
  const c0 = window.confirm.bind(window); window.confirm = m => c0(T(m));
})();
