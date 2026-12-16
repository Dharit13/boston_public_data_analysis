// Without JavaScript, all eight analyses and their source lists remain accessible.
const form = document.querySelector("#quality-controls");
const search = document.querySelector("#quality-search");
const coverage = document.querySelector("#quality-filter");
const count = document.querySelector("#quality-count");
const cards = [...document.querySelectorAll(".quality-card")];

function filterCards() {
  const query = search.value.trim().toLowerCase().split(/\s+/);
  let shown = 0;
  for (const card of cards) {
    const matches = coverage.value === "all" || card.dataset.tags.split(" ").includes(coverage.value);
    const text = card.textContent.toLowerCase();
    card.hidden = !matches || !query.every(word => text.includes(word));
    if (!card.hidden) shown++;
  }
  count.textContent = shown ? `${shown} of ${cards.length} analyses` : "No matches. Clear your search or reset the filters.";
}

form.addEventListener("submit", event => event.preventDefault());
search.addEventListener("input", filterCards);
coverage.addEventListener("change", filterCards);
form.addEventListener("reset", () => requestAnimationFrame(filterCards));
form.hidden = false;
filterCards();
