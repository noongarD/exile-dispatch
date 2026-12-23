'use strict';

(() => {
  const tree = window.TREE;
  const kinds = ['Mały pasyw', 'Notable', 'Keystone', 'Mastery', 'Gniazdo na klejnot', 'Punkt startowy'];
  const name = i => tree.nodes[i][3] || kinds[tree.nodes[i][2]];
  const url = i => 'wezel.html?id=' + encodeURIComponent(tree.ids[i]);
  function icon(i, size) {
    const index = tree.nodes[i][7];
    if (index < 0) return null;
    const sprite = document.createElement('span');
    sprite.className = 'node-icon';
    sprite.setAttribute('aria-hidden', 'true');
    sprite.style.width = sprite.style.height = size + 'px';
    sprite.style.backgroundSize = tree.iconCols * size + 'px auto';
    sprite.style.backgroundPosition = -(index % tree.iconCols) * size + 'px ' +
      -Math.floor(index / tree.iconCols) * size + 'px';
    return sprite;
  }
  window.nodeWiki = { name, url, kinds };

  const article = document.querySelector('#node-article');
  if (!article) return;
  const byId = new Map(tree.ids.map((id, i) => [String(id), i]));
  const params = new URLSearchParams(location.search);
  const id = params.get('id');
  const search = params.get('szukaj');
  if (search) {
    const back = document.querySelector('#wiki-return');
    back.href = 'planer.html?szukaj=' + encodeURIComponent(search) + '#wiki';
    back.textContent = 'Wróć do wyników wyszukiwania';
  }
  const index = byId.get(id);
  if (index === undefined) {
    document.querySelector('h1').textContent = 'Nie znaleziono węzła';
    article.textContent = tree.legacy?.ids.includes(id)
      ? 'Ten pasyw był dostępny w eksporcie 0.5.5. Brakuje go w drzewku ' + tree.version + '.'
      : 'Otwórz aktualne hasło z listy pasywów w wiki.';
    return;
  }

  const [, , kind, , stats, ascendancy, classStarts] = tree.nodes[index];
  const data = window.NODE_DETAILS;
  const extra = data.nodes[id] || {};
  const heading = name(index);
  document.title = heading + ' | Wiki Exile Dispatch';
  document.querySelector('h1').textContent = heading;
  const canonical = document.createElement('link');
  canonical.rel = 'canonical';
  canonical.href = 'https://noongard.github.io/exile-dispatch/' + url(index);
  document.head.append(canonical);

  const add = (parent, tag, content) => {
    const element = document.createElement(tag);
    if (content !== undefined) element.textContent = content;
    parent.append(element);
    return element;
  };
  const link = (parent, label, href) => {
    const anchor = add(parent, 'a', label);
    anchor.href = href;
    return anchor;
  };
  const nodeLink = (parent, i) => link(parent, name(i), url(i));
  const ascName = key => tree.asc[key] || key;
  const section = document.querySelector('#node-description');
  let description = 'Typ węzła: ' + kinds[kind] + '.';
  if (ascendancy) description += ' Ascendancy: ' + ascName(ascendancy) + '.';
  const startingClasses = Array.isArray(classStarts) ? classStarts :
    Number.isInteger(classStarts) && classStarts >= 0 ? [classStarts] : [];
  if (startingClasses.length) {
    description += ' Start klas: ' + startingClasses.map(c => tree.classes[c].name).join(', ') + '.';
  }
  add(section, 'p', description);
  const explanations = [
    'Mały pasyw daje niewielki bonus. Zwykle leży na drodze do notable.',
    'Notable to mocniejszy pasyw, zwykle na końcu grupy małych pasywów.',
    'Keystone mocno zmienia zasady gry: daje dużą korzyść, często z wadą. Przeczytaj cały efekt, zanim go weźmiesz.',
    '',
    'W to gniazdo wkładasz klejnot. Możesz go później wyjąć lub wymienić.',
    'Od tego miejsca zaczyna się drzewko.'
  ];
  if (explanations[kind]) add(section, 'p', explanations[kind]);

  if (!ascendancy && kind !== 3 && kind !== 5 && !extra.unlock) {
    // Te same zasady drogi co w planerze: bez mastery, ascendancy i przechodzenia przez starty. Dodatkowo bez węzłów z warunkiem odblokowania.
    const open = i => tree.nodes[i][2] !== 3 && tree.nodes[i][2] !== 5 && !tree.nodes[i][5] &&
      !data.nodes[tree.ids[i]]?.unlock;
    const adjacent = tree.nodes.map(() => []);
    for (const [a, b] of tree.edges) {
      adjacent[a].push(b);
      adjacent[b].push(a);
    }
    const distance = new Map([[index, 0]]);
    const queue = [index];
    const found = [];
    for (let head = 0; head < queue.length; head++) {
      const current = queue[head];
      for (const next of adjacent[current]) {
        if (distance.has(next)) continue;
        distance.set(next, distance.get(current) + 1);
        const starts = tree.nodes[next][6];
        const classes = (Array.isArray(starts) ? starts : Number.isInteger(starts) && starts >= 0 ? [starts] : [])
          .map(c => tree.classes[c].name).filter(n => n !== 'Marauder' && n !== 'Templar');
        if (classes.length) found.push([classes.join(' / '), distance.get(next)]);
        if (open(next)) queue.push(next);
      }
    }
    if (found.length) {
      add(section, 'h2', 'Ile punktów od startu');
      add(section, 'p', 'Najkrótsza droga w drzewku, razem z tym węzłem. Im mniej, tym łatwiej po niego sięgnąć.');
      const list = add(section, 'ul');
      for (const [label, points] of found) add(list, 'li', label + ': ' + points);
    }
  }
  if (extra.recipe) {
    add(section, 'h2', 'Bez wydawania punktu: amulet');
    add(section, 'p', 'Ten notable można dodać do amuletu (instilling) z trzech Liquid Emotions, które wypadają z mechaniki Delirium. Przepis z eksportu gry, w tej kolejności:');
    const list = add(section, 'ol');
    list.lang = 'en';
    for (const emotion of extra.recipe) add(list, 'li', emotion.replace(/([a-z])([A-Z])/g, '$1 $2'));
    link(add(section, 'p'), 'Jak działa instilling (poe2wiki)', 'https://www.poe2wiki.net/wiki/Instilling');
  }
  if (id === '34313') {
    add(section, 'h2', 'W praktyce');
    add(section, 'p', 'Wrogowie rzadziej trafiają cię krytycznie. Gra sprawdza ich szansę na krytyk dwa razy. Oba losowania muszą się powieść, więc zwykłe 10% szansy spada do 1%.');
    add(section, 'p', 'Gdy wróg cię trafi, gra losuje obrażenia tego trafienia dwa razy i wybiera niższy wynik.');
  }
  if (extra.unlock || extra.choice || extra.skill) {
    add(section, 'h2', 'Odblokowanie i mechanika');
    if (extra.unlock) {
      const { ascendancy: requiredAsc, nodes } = extra.unlock;
      if (id === '17894') add(section, 'p', 'Ten pasyw jest domyślnie ukryty.');
      if (requiredAsc) add(section, 'p', 'Wymagane ascendancy: ' + ascName(requiredAsc) + '.');
      if (nodes?.length) {
        add(section, 'p', nodes.length === 1 ? 'Węzeł wymagany do odblokowania' : 'Węzły powiązane z odblokowaniem');
        const list = add(section, 'ul');
        for (const requiredId of nodes) {
          const item = add(list, 'li');
          const requiredIndex = byId.get(String(requiredId));
          if (requiredIndex === undefined) item.textContent = 'Węzeł ' + requiredId;
          else nodeLink(item, requiredIndex);
        }
      }
    }
    const parent = byId.get(String(extra.choice));
    if (parent !== undefined && parent !== index) {
      const line = add(section, 'p', 'Opcja węzła ');
      nodeLink(line, parent);
    }
    if (extra.skill) add(section, 'p', 'Przyznaje umiejętność ' + extra.skill + '.');
  }
  if (extra.flavour) add(section, 'blockquote', extra.flavour.join(' ')).lang = 'en';

  const neighbors = new Set();
  for (const [a, b] of tree.edges) {
    if (a === index) neighbors.add(b);
    if (b === index) neighbors.add(a);
  }
  if (neighbors.size) {
    add(section, 'h2', 'Połączenia w eksporcie');
    const list = add(section, 'ul');
    for (const neighbor of neighbors) {
      const item = add(list, 'li');
      nodeLink(item, neighbor);
      const effects = tree.nodes[neighbor][4];
      if (effects.length) {
        item.append(': ');
        const text = add(item, 'span');
        text.lang = 'en';
        window.effectGlossary.append(text, effects.join('; '));
      }
    }
  }
  if (kind !== 3) link(add(section, 'p'), 'Pokaż na drzewku', 'planer.html?wezel=' + encodeURIComponent(id) + '#planer');

  add(section, 'h2', 'Wersja i źródła');
  const source = add(section, 'p');
  link(source, 'Oficjalny eksport drzewka GGG ' + data.version,
    'https://github.com/grindinggear/poe2-skilltree-export/blob/' + data.revision + '/data.json');
  if (id === '17894') {
    add(section, 'p', 'Dodano w wersji 0.4.0.');
    link(add(section, 'p'), 'Historia zmian w Path of Exile 2 Wiki',
      'https://www.poe2wiki.net/wiki/Her_Final_Bite');
  }
  if (id === '34313') {
    link(add(section, 'p'), 'Jak działają Lucky i Unlucky w PoE 2', 'https://www.poe2wiki.net/wiki/Luck');
  }

  const facts = document.querySelector('#node-facts');
  add(facts, 'h2', 'Efekty');
  const sprite = icon(index, 96);
  if (sprite) facts.append(sprite);
  if (stats.length) {
    const list = add(facts, 'ul');
    list.lang = 'en';
    list.setAttribute('data-glossary-region', '');
    let hasGlossary = false;
    for (const stat of stats) {
      if (window.effectGlossary.append(add(list, 'li'), stat)) hasGlossary = true;
    }
    if (hasGlossary) {
      add(facts, 'p', 'Najedź na podkreślony termin lub go wybierz, aby zobaczyć objaśnienie.').className = 'glossary-hint';
    }
  } else add(facts, 'p', 'Brak tekstu efektu w eksporcie.');
  const terms = window.effectGlossary.entries.filter(([names]) =>
    stats.some(stat => names.some(term => new RegExp('\\b' + term + '\\b', 'i').test(stat))));
  if (terms.length) {
    add(facts, 'h2', 'Pojęcia z tego efektu');
    for (const [names, text] of terms) {
      const line = add(facts, 'p');
      add(line, 'b', names[0]).lang = 'en';
      line.append(': ' + text);
    }
  }
  add(facts, 'p', 'ID węzła: ' + id);
})();
