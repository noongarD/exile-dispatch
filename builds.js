const filters = document.querySelector(".build-filters");
const { search, character, style } = filters.elements;
const sections = [...document.querySelectorAll(".build-section")].map(section => ({
  section,
  cards: [...section.querySelectorAll(".build-card")].map(card => ({
    card,
    text: normalize(card.textContent)
  }))
}));
const count = filters.querySelector("output");
const empty = document.querySelector(".build-empty");
const more = document.querySelector(".build-more");

function normalize(value) {
  return value.toLocaleLowerCase("pl").normalize("NFD")
    .replace(/\p{Diacritic}/gu, "").replace(/ł/g, "l");
}

function updateBuilds() {
  const words = normalize(search.value).trim().split(/\s+/).filter(Boolean);
  let total = 0;
  if (words.length || character.value || style.value) more.open = true;

  for (const { section, cards } of sections) {
    let visible = 0;
    for (const { card, text } of cards) {
      const match = (!character.value || card.dataset.class === character.value)
        && (!style.value || card.dataset.style === style.value)
        && words.every(word => text.includes(word));

      card.hidden = !match;
      visible += Number(match);
    }
    section.hidden = visible === 0;
    total += visible;
  }

  count.textContent = `Wyniki: ${total}`;
  empty.hidden = total !== 0;
}

filters.addEventListener("input", updateBuilds);
filters.addEventListener("reset", () => requestAnimationFrame(updateBuilds));
filters.addEventListener("submit", event => event.preventDefault());
window.addEventListener("pageshow", updateBuilds);
updateBuilds();
filters.hidden = false;
