/* Wspólne UI: menu na telefonie, zaznaczenie bieżącego działu, zwijanie listy filmów. Bez JS strona pokazuje pełne menu i wszystkie filmy. */
(function () {
  'use strict';
  const top = document.querySelector('.site-top');
  if (top) {
    const nav = top.querySelector('nav');
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'menu-btn';
    btn.textContent = 'Menu';
    nav.id = nav.id || 'site-nav';
    btn.setAttribute('aria-controls', nav.id);
    const set = open => {
      top.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', String(open));
      btn.textContent = open ? 'Zamknij' : 'Menu';
    };
    set(false);
    btn.addEventListener('click', () => set(!top.classList.contains('open')));
    nav.addEventListener('click', e => { if (e.target.closest('a')) set(false); });
    document.addEventListener('keydown', e => {
      if (e.key === 'Escape' && top.classList.contains('open')) { set(false); btn.focus(); }
    });
    nav.before(btn);
    document.documentElement.classList.add('has-menu');

    const links = [...nav.querySelectorAll('a[href^="#"]')];
    const parts = links.map(a => document.getElementById(a.hash.slice(1)));
    if (links.length) {
      let queued = false;
      const mark = () => {
        queued = false;
        let now = -1, best = -Infinity;
        parts.forEach((p, i) => {
          if (!p) return;
          const r = p.getBoundingClientRect();
          if (r.top <= 120 && r.bottom > 120 && r.top > best) { best = r.top; now = i; }
        });
        links.forEach((a, i) => i === now ? a.setAttribute('aria-current', 'true') : a.removeAttribute('aria-current'));
      };
      addEventListener('scroll', () => { if (!queued) { queued = true; requestAnimationFrame(mark); } }, { passive: true });
      mark();
    }
  }

  const grid = document.getElementById('sg');
  if (grid) {
    const more = document.createElement('button');
    more.type = 'button';
    more.className = 'sg-more';
    const fit = () => {
      more.hidden = !grid.classList.contains('few') || grid.children.length <= 8;
      more.textContent = 'Pokaż wszystkie (' + grid.children.length + ')';
    };
    grid.classList.add('few');
    more.addEventListener('click', () => {
      const next = grid.children[8];
      grid.classList.remove('few');
      fit();
      if (next) next.focus();
    });
    grid.after(more);
    new MutationObserver(fit).observe(grid, { childList: true });
    fit();
  }
})();
