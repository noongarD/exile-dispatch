/* Safe DOM renderer for window.VIDEOS (no innerHTML, strict https:// URL check, accessible filters). */
(function () {
  'use strict';

  const DATA = window.VIDEOS;
  const grid = document.getElementById('sg');
  if (!DATA || !Array.isArray(DATA.shorts) || !grid) return;

  const CATEGORIES = [
    { key: 'all', label: 'Wszystkie' },
    { key: 'start', label: 'Na start' },
    { key: 'mechaniki', label: 'Mechaniki' },
    { key: 'klasy', label: 'Klasy' },
    { key: 'endgame', label: 'Endgame' }
  ];

  function isSafeHttps(url) {
    return typeof url === 'string' && /^https:\/\/[^\s<>"]+$/.test(url);
  }

  function isSafeLocalThumb(path) {
    return typeof path === 'string' && /^[a-zA-Z0-9._/-]+\.(webp|png|jpg|jpeg)$/.test(path) && !path.includes('..');
  }

  function buildCard(item) {
    if (!isSafeHttps(item.url) || !isSafeLocalThumb(item.thumb)) return null;

    const link = document.createElement('a');
    link.className = 'sc';
    link.href = item.url;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    link.dataset.category = item.category || 'start';

    const img = document.createElement('img');
    img.src = item.thumb;
    img.width = Number(item.width) || 270;
    img.height = Number(item.height) || 480;
    img.alt = '';
    img.loading = 'lazy';
    img.decoding = 'async';

    const caption = document.createElement('span');
    caption.textContent = item.title || '';

    link.appendChild(img);
    link.appendChild(caption);
    return link;
  }

  function renderGrid(activeCategory) {
    const frag = document.createDocumentFragment();
    let count = 0;
    for (const item of DATA.shorts) {
      if (activeCategory !== 'all' && item.category !== activeCategory) continue;
      const card = buildCard(item);
      if (card) {
        frag.appendChild(card);
        count++;
      }
    }
    grid.replaceChildren(frag);
    grid.setAttribute('data-visible-count', String(count));
  }

  const filterHost = document.getElementById('sg-filters');
  if (filterHost) {
    let current = 'all';
    const buttons = [];
    const frag = document.createDocumentFragment();

    for (const cat of CATEGORIES) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'sg-filter-btn';
      btn.textContent = cat.label;
      btn.setAttribute('aria-pressed', cat.key === current ? 'true' : 'false');
      btn.addEventListener('click', function () {
        current = cat.key;
        for (const b of buttons) {
          b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
        }
        renderGrid(current);
      });
      buttons.push(btn);
      frag.appendChild(btn);
    }
    filterHost.replaceChildren(frag);
  }

  renderGrid('all');
})();
