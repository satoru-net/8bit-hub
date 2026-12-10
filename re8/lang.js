// 英語 / 日本語の 切りかえ。index.html の ゲーム一覧の 前で 読む (この 時点で 上の 部品は できて いる)
// 決め方: localStorage 're8-lang' (自分で えらんだ 言語) → なければ DEF (ブラウザの 言語)
// 日本語の 文字を そのまま 鍵に して、英語に おきかえる。あとから 出る 文字も MutationObserver で おきかえる
(() => {
  const DEF = (/^ja\b/i.test(navigator.language || '') ? 'ja' : 'en');   // ブラウザの 言語で 自動: 日本語なら 日本語、それ以外は 英語 (2026-12-10、持ち主の 指示)。自分で えらんだら そちらが 優先
  let L = DEF; try { L = localStorage.getItem('re8-lang') || DEF; } catch (_) {}
  window.LANG = L;
  const EN = window.EN_UI || {}, RX = window.EN_RX || [];
  Object.assign(EN, window.EN_GAMES || {});
  const T = s => { if (L !== 'en' || typeof s !== 'string') return s; const k = s.trim(); if (!k) return s;
    let v = EN[k]; if (v === undefined) { for (const [r, f] of RX) { const m = k.match(r); if (m) { v = f.replace(/\$(\d)/g, (_, i) => T(m[i])); break; } } }
    return v === undefined ? s : s.replace(k, v); };
  window.T = T;
  document.documentElement.lang = L;
  // ≡ の サイドメニュー (2026-12-10): 日本語 / English の 切りかえと 主な リンク。ボタンの id は 前の まま langb (hub.js が ログインの 横に 動かす)
  const h1 = document.querySelector('.mast') || document.querySelector('h1');
  if (h1) {
    const J = L !== 'en', b = document.createElement('button'); b.id = 'langb'; b.type = 'button'; b.className = 'sideb';
    b.setAttribute('aria-label', J ? 'メニュー' : 'Menu'); b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', 'sidenav');
    b.innerHTML = '<span></span><span></span><span></span>';
    const d = document.createElement('div'); d.id = 'sidenav'; d.hidden = true;
    // テーマ: ホワイト (ふだん)・ダーク・ピンク・ターミナル。えらぶと すぐ かわり、この 端末に おぼえる (2026-12-10)
    const TH = [['white', 'ホワイト', 'White'], ['dark', 'ダーク', 'Dark'], ['pink', 'ピンク', 'Pink'], ['term', 'ターミナル', 'Terminal']];
    const thNow = () => { try { return localStorage.getItem('re8-theme') || 'white'; } catch (_) { return 'white'; } };
    const ln = (code, name) => `<button type="button" data-lang="${code}" aria-pressed="${L === code}">${name}</button>`;
    d.innerHTML = `<div class="sd-bg"></div><nav class="sd" aria-label="${J ? 'メニュー' : 'Menu'}"><button type="button" class="sd-x" aria-label="${J ? '閉じる' : 'Close'}">×</button>` +
      `<h3>${J ? '言語' : 'Language'}</h3><div class="sd-lang">${ln('ja', '日本語')}${ln('en', 'English')}</div>` +
      `<h3>${J ? 'テーマ' : 'Theme'}</h3><div class="sd-theme">${TH.map(([k, ja, en]) => `<button type="button" data-theme="${k}" aria-pressed="${thNow() === k}"><i></i>${J ? ja : en}</button>`).join('')}</div>` +
      `<h3>${J ? 'マイ リスト' : 'My lists'}</h3><a href="/?g=fav" data-go="fav">★ ${J ? 'お気に入り' : 'Favorites'}</a><a href="/?g=hist" data-go="hist">▶ ${J ? 'プレイした ゲーム' : 'Played'}</a>` +
      `<h3>${J ? 'メニュー' : 'Menu'}</h3><a href="/about.html">${J ? '8BIT-HUB とは' : 'About 8BIT-HUB'}</a><a href="/">${J ? '遊ぶ' : 'Play'}</a><a href="/#learn">${J ? '入門' : 'Learn'}</a><a href="/#make">${J ? '作る' : 'Make'}</a>` +
      `<a href="/credits.html">${J ? 'クレジット' : 'Credits'}</a><a href="https://git.satoru.net/emu-bit8-game/source/">${J ? 'ソース' : 'Source'}</a></nav>`.replace('</nav>', `<h3>${J ? '姉妹サイト' : 'Sister site'}</h3><a href="https://basic-hub.satoru.net/">BASIC-HUB<small>${J ? 'BASIC の コードが 集まる 場所' : 'The hub for BASIC code'}</small></a></nav>`);
    document.body.appendChild(d);   // iPhone の Safari は スクロールする 箱の 中の fixed を 切るので body に 置く
    const open = o => { d.hidden = !o; b.setAttribute('aria-expanded', String(o)); document.documentElement.classList.toggle('sd-open', o); if (o) d.querySelector('.sd-x').focus(); else b.focus(); };
    b.onclick = () => open(d.hidden);
    d.onclick = e => { const t = e.target;
      if (t.closest('[data-theme]')) { const v = t.closest('[data-theme]').dataset.theme, h = document.documentElement; try { localStorage.setItem('re8-theme', v); } catch (_) {}
        TH.forEach(([k]) => h.classList.toggle('th-' + k, k === v && k !== 'white')); d.querySelectorAll('[data-theme]').forEach(x => x.setAttribute('aria-pressed', String(x.dataset.theme === v))); return; }
      if (t.closest('[data-lang]')) { const v = t.closest('[data-lang]').dataset.lang; if (v !== L) { try { localStorage.setItem('re8-lang', v); } catch (_) {} location.reload(); } else open(false); return; }
      if (t.classList.contains('sd-bg') || t.classList.contains('sd-x') || t.closest('a')) open(false); };
    addEventListener('keydown', e => { if (e.key === 'Escape' && !d.hidden) open(false); });
    h1.appendChild(b);
  }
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
