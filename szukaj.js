'use strict';

/* Wyszukiwarka całej strony (szukaj.html). Indeks powstaje w przeglądarce z tych samych plików, które widzi czytelnik. */
(() => {
  const PAGES = [
    ['./', 'Strona główna'], ['pytania.html', 'Pytania'], ['poradniki.html', 'Poradniki'],
    ['buildy-1-0.html', 'Buildy'], ['endgame.html', 'Próby i mapy'], ['nagrody.html', 'Nagrody z kampanii'],
    ['waluty.html', 'Waluty'], ['gemy.html', 'Gemy'], ['szukanie-w-grze.html', 'Szukanie w grze'],
    ['aktualizacja-1-0.html', 'Nowości'], ['zasady.html', 'Zasady strony']
  ];
  const GROUPS = ['Poradniki i strony', 'Gemy', 'Drzewko: keystone i notable', 'Słownik pojęć', 'Filmy'];
  const HEADING = 'h1,h2,h3,h4,summary';
  const BOX = 'details,li,article,section';
  const BLOCK = 'p,li,div,dt,dd,tr,td,th,ul,ol,br,label,figcaption,details,article,section,.steps a>*,.build-tags>*';
  const SKIP = 'script,style,noscript,template,svg,button,select,input,textarea,[aria-hidden="true"],.sx-jump,.sx-other,.sheets';
  const STEP = 8;

  const $ = id => document.getElementById(id);
  const input = $('sf-q');
  const el = (tag, cls, text) => {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  };
  /* „sluga” ma znaleźć „sługa”; długość tekstu zostaje ta sama, więc pozycje pasują do oryginału */
  const plain = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ł/g, 'l');
  const squash = s => s.replace(/\s+/g, ' ').trim().normalize('NFC');
  /* bez końcowej samogłoski, żeby „mapy” znalazło „mapa” i „map” */
  const stem = w => w.length >= 4 && /[aeiouy]$/.test(w) ? w.slice(0, -1) : w;
  /* w angielskim tekście po skróconym słowie może być tylko samogłoska i „s”: „aury” znajdzie „auras”, ale „mine” nie znajdzie „minion” */
  const has = (e, w) => e.pl.includes(stem(w)) || e.en.includes(w) || new RegExp(stem(w).replace(/\W/g, '\\$&') + '[aeiouy]?s?\\b').test(e.en);

  const item = (group, title, text, url, note, pl = title + ' ' + text + ' ' + (note || ''), en = '') => ({ group, title, text, url, note, t: plain(title), pl: plain(pl), en: plain(en) });

  /* Dzieli stronę na kawałki według nagłówków i pytań, tak żeby wynik prowadził w konkretne miejsce. */
  function pageItems(doc, url, label) {
    const main = doc.querySelector('main');
    const seen = new Map();
    const chunks = [{ title: label, text: '', url }];
    let now = chunks[0];
    const opened = new Set();
    function open(heading) {
      if (opened.has(heading)) return;
      opened.add(heading);
      const title = window.headingText(heading);
      const nr = seen.get(title) || 0;
      seen.set(title, nr + 1);
      /* „Pokaż wszystkie” to przycisk, nie temat */
      if (!title || title.startsWith('Pokaż')) return;
      const kind = heading.closest('.build-card')?.querySelector('.build-ascendancy');
      now = { title: kind ? squash(kind.textContent) + ': ' + title : title, text: '', url: url + '?pokaz=' + encodeURIComponent(title) + (nr ? '&nr=' + nr : '') };
      chunks.push(now);
      for (const tag of heading.querySelectorAll('.sx-tag')) now.text += tag.textContent + ' ';
    }
    (function walk(node) {
      for (const child of node.childNodes) {
        if (child.nodeType === 3) { now.text += child.data; continue; }
        if (child.nodeType !== 1 || child.matches(SKIP)) continue;
        if (child.matches(HEADING)) { open(child); continue; }
        const back = now;
        /* etykiety nad nagłówkiem karty (np. nazwa ascendancy) należą do tej karty */
        const head = child.matches('article,li') && child.querySelector('h3,h4');
        if (head) open(head);
        walk(child);
        if (child.matches(BOX)) now = back;
        if (child.matches(BLOCK)) now.text += ' ';
      }
    })(main);
    return chunks.filter(c => squash(c.text))
      .map(c => item(0, c.title, squash(c.text), c.url, label));
  }

  function dataItems() {
    const out = [];
    for (const g of window.GEMS?.gems || []) {
      const note = g.k === 's' ? 'Gem wsparcia' : 'Gem';
      out.push(item(1, g.n, g.p + ' ' + g.d, 'gemy.html?szukaj=' + encodeURIComponent(g.n), note, g.p + ' ' + note, g.n + ' ' + g.d));
    }
    const tree = window.TREE;
    if (tree && window.nodeWiki) {
      const done = new Set();
      tree.nodes.forEach((n, i) => {
        if (n[2] !== 1 && n[2] !== 2) return;
        const stats = squash(n[4].join(' · '));
        const key = n[3] + '|' + stats + '|' + n[5];
        if (done.has(key)) return;
        done.add(key);
        const note = window.nodeWiki.kinds[n[2]] + (n[5] && tree.asc[n[5]] ? ' · ' + tree.asc[n[5]] : '');
        const name = window.nodeWiki.name(i);
        out.push(item(2, name, stats, window.nodeWiki.url(i), note, '', name + ' ' + stats + ' ' + note));
      });
    }
    for (const [names, text] of window.effectGlossary?.entries || []) {
      out.push({ ...item(3, names[0], text, 'planer.html?tab=glossary#wiki'), full: true });
    }
    const videos = window.VIDEOS ? [window.VIDEOS.featured, ...window.VIDEOS.shorts] : [];
    for (const v of videos.filter(Boolean)) {
      const where = v.platform === 'tiktok' ? 'TikTok' : 'YouTube';
      out.push(item(4, v.title, v.subtitle || '', v.url, 'Film · ' + where + (v.lang ? ' · ' + v.lang : '')));
    }
    return out;
  }

  /* Dopisuje tekst do elementu i zaznacza znalezione słowa. */
  function marked(target, text, list) {
    const flat = plain(text);
    let at = 0;
    while (at < text.length) {
      let start = -1, length = 0;
      for (const w of list) {
        const i = flat.indexOf(w, at);
        if (i >= 0 && (start < 0 || i < start || (i === start && w.length > length))) { start = i; length = w.length; }
      }
      if (start < 0) break;
      target.append(text.slice(at, start), el('mark', '', text.slice(start, start + length)));
      at = start + length;
    }
    target.append(text.slice(at));
  }

  function snippet(text, list) {
    const flat = plain(text);
    const hits = list.map(w => flat.indexOf(w)).filter(i => i >= 0);
    let from = hits.length ? Math.max(0, Math.min(...hits) - 60) : 0;
    if (from) from = text.indexOf(' ', from) + 1;
    const cut = text.slice(from, from + 170);
    return (from ? '… ' : '') + cut + (from + 170 < text.length ? ' …' : '');
  }

  function result(entry, list) {
    const li = el('li', 'sx-card');
    const h = el('h3'), link = el('a');
    link.href = entry.url;
    if (entry.group === 4) link.rel = 'noopener';
    marked(link, entry.title, list);
    h.append(link);
    li.append(h);
    if (entry.note) li.append(el('p', 'sx-meta', entry.note));
    if (entry.text) {
      const p = el('p');
      marked(p, entry.full ? entry.text : snippet(entry.text, list), list);
      li.append(p);
    }
    return li;
  }

  let index = [];
  let ready = false;
  const shown = [];

  function render() {
    const q = input.value.trim();
    const list = plain(q).split(/\s+/).filter(Boolean);
    const stems = list.map(stem);
    const out = $('sf-out');
    $('sf-examples').hidden = q.length >= 2;
    history.replaceState(null, '', q ? '?q=' + encodeURIComponent(q) : location.pathname);
    if (q.length < 2) {
      out.replaceChildren();
      $('sf-count').textContent = q ? 'Wpisz co najmniej 2 litery.' : '';
      return;
    }
    if (!ready) { $('sf-count').textContent = 'Wczytuję strony…'; return; }
    const rank = e => stems.every(w => e.t.includes(w)) ? 2 : stems.some(w => e.t.includes(w)) ? 1 : 0;
    const hits = index.filter(e => list.every(w => has(e, w))).sort((a, b) => rank(b) - rank(a));
    const sections = [];
    GROUPS.forEach((name, g) => {
      const found = hits.filter(e => e.group === g);
      if (!found.length) return;
      const limit = shown[g] || STEP;
      const section = el('section');
      section.append(el('h2', '', name + ' (' + found.length + ')'));
      const ul = el('ul', 'sf-list');
      ul.append(...found.slice(0, limit).map(e => result(e, stems)));
      section.append(ul);
      if (found.length > limit) {
        const more = el('button', 'sx-btn', 'Pokaż więcej (zostało ' + (found.length - limit) + ')');
        more.type = 'button';
        more.addEventListener('click', () => {
          shown[g] = limit + STEP * 2;
          render();
          const next = $('sf-out').querySelector('[data-group="' + g + '"] li:nth-child(' + (limit + 1) + ') a');
          if (next) next.focus();
        });
        section.append(more);
      }
      section.dataset.group = g;
      sections.push(section);
    });
    out.replaceChildren(...sections);
    $('sf-count').textContent = hits.length ? 'Znaleziono: ' + hits.length
      : 'Nic nie pasuje. Spróbuj krótszego słowa albo angielskiej nazwy.';
  }

  let timer;
  const search = () => { shown.length = 0; render(); };
  input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(search, 150); });
  input.form.addEventListener('submit', e => { e.preventDefault(); clearTimeout(timer); search(); });
  for (const button of $('sf-examples').querySelectorAll('button')) {
    button.addEventListener('click', () => { input.value = button.textContent; search(); input.focus(); });
  }
  input.value = new URLSearchParams(location.search).get('q') || '';
  search();

  Promise.all(PAGES.map(([url, label]) => fetch(url)
    .then(r => { if (!r.ok) throw new Error(r.status); return r.text(); })
    .then(html => pageItems(new DOMParser().parseFromString(html, 'text/html'), url, label))
    .catch(() => null)))
    .then(pages => {
      index = pages.filter(Boolean).flat().concat(dataItems());
      ready = true;
      render();
      if (pages.includes(null)) $('sf-count').textContent += ' Części stron nie udało się wczytać, odśwież stronę.';
    });
})();
