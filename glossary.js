'use strict';

(() => {
  // Definitions in plain Polish, based on poe2wiki.net/wiki/List_of_keywords.
  // The Luck and Critical hit articles provide the two-roll and critical hit rules.
  // Desync: poewiki.net/wiki/Desync (the same idea in any online game). Giant's Blood: GGG tree export.
  // Charm, Support Gem, Keystone and Ascendancy: their articles on poe2wiki.net.
  const entries = [
    [['Unlucky'], 'Gra losuje wynik dwa razy i bierze gorszy dla wykonującego. Przy szansie na trafienie krytyczne oba losowania muszą dać krytyk, żeby trafienie było krytyczne.'],
    [['Lucky'], 'Gra losuje wynik dwa razy i bierze lepszy dla wykonującego. Przy szansie na krytyk wystarczy, że powiedzie się jedno losowanie.'],
    [['Critical Hit Chance'], 'Szansa, że trafienie będzie krytyczne, czyli zada dodatkowe obrażenia.'],
    [['Critical Damage Bonus'], 'Dodatkowe obrażenia wynikające z tego, że trafienie jest krytyczne.'],
    [['Critical Hit', 'Critical Hits', 'Critically Hit', 'Critically Hitting', 'Critically Striking'], 'Trafienie krytyczne zadaje dodatkowe obrażenia w porównaniu ze zwykłym trafieniem.'],
    [['Culling Strike', 'Culling Strikes'], 'Trafienie od razu dobija wroga, jeśli ten ma odpowiednio mało życia. Próg zależy od rodzaju wroga.'],
    [['Hit', 'Hits', 'Hitting'], 'Jednorazowe trafienie, na przykład mieczem lub pociskiem. Obrażenia zadawane z upływem czasu, np. przez truciznę, nie są trafieniami.'],
    [['Damage over Time'], 'Obrażenia zadawane stopniowo przez określony czas, np. przez truciznę albo podpalenie.'],
    [['Armour'], 'Pancerz zmniejsza fizyczne obrażenia od trafień. Przy tej samej wartości pancerza mocniejsze trafienia trudniej osłabić.'],
    [['Energy Shield'], 'Tarcza energetyczna to dodatkowa warstwa ochrony, która zwykle przyjmuje obrażenia przed życiem. Może się odnawiać po przerwie w otrzymywaniu obrażeń.'],
    [['Evasion Rating', 'Evasion'], 'Unik daje szansę, że trafienie wroga nie dojdzie do skutku. Niektórych trafień obszarowych nie da się uniknąć w ten sposób.'],
    [['Accuracy Rating', 'Accuracy'], 'Celność pomaga atakom trafić przeciwnika, zwłaszcza gdy ma wysoki unik.'],
    [['Block Chance', 'Block', 'Blocking', 'Blocked'], 'Blok pozwala zatrzymać możliwe do zablokowania trafienie. Nie każde trafienie da się zablokować.'],
    [['Fire Resistance', 'Cold Resistance', 'Lightning Resistance', 'Chaos Resistance', 'Elemental Resistances', 'Elemental Resistance', 'Resistances'], 'Odporność zmniejsza otrzymywane obrażenia danego typu. Żywioły to ogień, zimno i błyskawice. Chaos ma własną odporność.'],
    [['Elemental Damage'], 'Obrażenia od ognia, zimna lub błyskawic.'],
    [['Ailments', 'Ailment'], 'Dodatkowe efekty związane z typem obrażeń, np. podpalenie od ognia albo zamrożenie od zimna.'],
    [['Magnitude', 'Magnitudes'], 'Siła efektu. Na przykład większa siła wychłodzenia oznacza mocniejsze spowolnienie.'],
    [['Bleeding', 'Bleed'], 'Krwawienie zadaje fizyczne obrażenia z upływem czasu.'],
    [['Poison', 'Poisoned', 'Poisons'], 'Trucizna zadaje obrażenia od chaosu z upływem czasu.'],
    [['Ignite', 'Ignited', 'Ignites'], 'Podpalenie zadaje obrażenia od ognia z upływem czasu.'],
    [['Chill', 'Chilled'], 'Wychłodzenie spowalnia działanie trafionego celu.'],
    [['Freeze', 'Frozen'], 'Zamrożenie na krótko uniemożliwia celowi działanie.'],
    [['Shock', 'Shocked'], 'Porażenie sprawia, że cel otrzymuje więcej obrażeń.'],
    [['Exposure'], 'Osłabienie, które obniża odporność celu na odpowiedni żywioł.'],
    [['Heavy Stun'], 'Silne ogłuszenie, które na chwilę obezwładnia cel. Zwykle trzeba najpierw zapełnić jego pasek ogłuszenia.'],
    [['Spirit'], 'Zasób rezerwowany przez niektóre utrzymywane efekty, np. aury lub stałych sług.'],
    [['Minions', 'Minion'], 'Słudzy to przywołani sojusznicy, którzy walczą za ciebie lub cię wspierają.'],
    [['Totems', 'Totem'], 'Totem to stawiany w świecie sprzymierzeniec, który sam używa przypisanej umiejętności.'],
    [['Leech', 'Leeched', 'Leeching'], 'Odzyskujesz wskazany zasób, np. życie, w oparciu o obrażenia zadane wrogowi. Odzysk zwykle rozkłada się w czasie.'],
    [['Recoup', 'Recouped'], 'Odzyskujesz wskazany zasób stopniowo na podstawie obrażeń, które przyjąłeś od trafień.'],
    [['Recently'], 'W ciągu ostatnich 4 sekund.'],
    [['Cooldown Recovery Rate'], 'Tempo, w jakim mija czas oczekiwania na ponowne użycie umiejętności. Wyższe tempo pozwala użyć jej wcześniej.'],
    [['Ascendancy'], 'Specjalizacja klasy z własnym, małym drzewkiem. Odblokowujesz ją w próbach (Trials), pierwszy raz w Akcie 2 albo 3. Łącznie można zdobyć 8 punktów.'],
    [['Charm', 'Charms'], 'Mały przedmiot w pasku obok flaszek. Włącza się sam, gdy spełni się jego warunek, np. gdy coś zaczyna cię mrozić. Ładunki wracają za zabijanie, przy studniach i punktach kontrolnych.'],
    [['Desync'], 'Gra na twoim komputerze i na serwerze na chwilę się rozjeżdża: postać albo potwory są naprawdę gdzie indziej, niż widzisz. Potem wszystko przeskakuje na właściwe miejsce.'],
    [['Giant\'s Blood'], 'Keystone: dwuręczne topory, buławy i miecze możesz trzymać w jednej ręce. W zamian wymagania atrybutów broni (Martial Weapons) są potrojone, a życie z siły o połowę mniejsze.'],
    [['Keystone', 'Keystones'], 'Duży węzeł drzewka pasywnego, który mocno zmienia sposób gry. Zwykle coś daje i zarazem coś zabiera.'],
    [['Support Gem', 'Support Gems'], 'Gem wsparcia. Dokładasz go do gniazda umiejętności i zmienia jej działanie. Sam nie jest umiejętnością do użycia.']
  ];

  const definitions = new Map();
  for (const [names, text] of entries) {
    for (const name of names) definitions.set(name.toLowerCase(), text);
  }
  const alternatives = [...definitions.keys()].sort((a, b) => b.length - a.length);
  const pattern = new RegExp('\\b(?:' + alternatives.join('|') + ')\\b', 'gi');
  const descriptionIds = new Map();
  let active;
  let pinned = false;
  let bubble;

  const region = button => button.closest('[data-glossary-region], td') || button.closest('li') || button;

  function position() {
    if (!active) return;
    if (!active.isConnected) {
      hide();
      return;
    }
    const rect = active.getBoundingClientRect();
    const group = region(active).getBoundingClientRect();
    const height = bubble.offsetHeight;
    const width = bubble.offsetWidth;
    const viewport = document.documentElement;
    if (rect.bottom < 0 || rect.top > viewport.clientHeight) {
      hide();
      return;
    }
    bubble.style.left = Math.max(8, Math.min(rect.left, viewport.clientWidth - width - 8)) + 'px';
    const fitsBelow = group.bottom + height + 8 <= viewport.clientHeight;
    const fitsAbove = group.top - height >= 8;
    const top = fitsBelow ? group.bottom : fitsAbove ? group.top - height :
      Math.min(viewport.clientHeight - height - 8, rect.bottom);
    bubble.style.top = Math.max(8, top) + 'px';
  }

  function hide() {
    if (!active) return;
    active.removeAttribute('data-open');
    bubble.hidden = true;
    active = null;
    pinned = false;
  }

  function show(button, pin = false) {
    if (active && active !== button) hide();
    if (!bubble) {
      bubble = document.createElement('div');
      bubble.className = 'glossary-popup';
      bubble.lang = 'pl';
      bubble.setAttribute('aria-hidden', 'true');
      document.body.append(bubble);
    }
    active = button;
    pinned = pin;
    active.setAttribute('data-open', '');
    bubble.textContent = definitions.get(button.textContent.toLowerCase());
    bubble.hidden = false;
    position();
  }

  function append(parent, raw) {
    // Eksport GGG owija nazwy przyznawanych umiejętności znacznikiem <underline>{...}.
    const text = raw.replace(/<underline>\{([^}]*)\}/g, '$1');
    let cursor = 0;
    let found = false;
    for (const match of text.matchAll(pattern)) {
      const label = match[0];
      const explanation = definitions.get(label.toLowerCase());
      if (!descriptionIds.has(explanation)) {
        const description = document.createElement('span');
        description.id = 'glossary-definition-' + descriptionIds.size;
        description.lang = 'pl';
        description.hidden = true;
        description.textContent = explanation;
        document.body.append(description);
        descriptionIds.set(explanation, description.id);
      }
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'glossary-term';
      button.textContent = label;
      button.setAttribute('aria-describedby', descriptionIds.get(explanation));
      parent.append(text.slice(cursor, match.index), button);
      cursor = match.index + label.length;
      found = true;
    }
    parent.append(text.slice(cursor));
    return found;
  }

  const term = element => element instanceof Element && element.closest('.glossary-term');
  document.addEventListener('pointerover', event => {
    const button = term(event.target);
    if (event.pointerType !== 'touch' && button && !pinned && button !== active) show(button);
  });
  document.addEventListener('pointerout', event => {
    if (!active || pinned || active.matches(':focus-visible') || event.pointerType === 'touch') return;
    const group = region(active);
    if (!group.contains(event.target) && event.target !== bubble) return;
    if (group.contains(event.relatedTarget) || bubble.contains(event.relatedTarget)) return;
    hide();
  });
  document.addEventListener('focusin', event => {
    const button = term(event.target);
    if (button && button.matches(':focus-visible')) show(button);
  });
  document.addEventListener('focusout', event => {
    if (event.target === active) hide();
  });
  document.addEventListener('pointerdown', event => {
    if (active && !active.contains(event.target) && !bubble.contains(event.target)) hide();
  });
  document.addEventListener('click', event => {
    const button = term(event.target);
    if (!button) return;
    if (active === button && pinned) hide();
    else show(button, true);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && active) {
      event.preventDefault();
      hide();
    }
  });
  window.addEventListener('resize', position);
  document.addEventListener('scroll', position, true);

  window.effectGlossary = { append, hide, entries };
})();
