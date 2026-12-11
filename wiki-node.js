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
    back.href = 'index.html?szukaj=' + encodeURIComponent(search) + '#wiki';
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
    for (const neighbor of neighbors) nodeLink(add(list, 'li'), neighbor);
  }
  if (kind !== 3) link(add(section, 'p'), 'Pokaż na drzewku', 'index.html?wezel=' + encodeURIComponent(id) + '#planer');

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
  add(facts, 'p', 'ID węzła: ' + id);
})();
