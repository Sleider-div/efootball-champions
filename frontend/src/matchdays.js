const main = document.querySelector("main");
const title = document.createElement("h2");
const select = document.createElement("select");
const list = document.createElement("ul");

title.textContent = "Jornadas";
for (let round = 1; round <= 8; round++) {
  select.add(new Option(`Jornada ${round}`, round));
}
main.append(title, select, list);

async function load() {
  list.replaceChildren();
  const response = await fetch(`/api/tournaments/1/matchdays/${select.value}`);
  if (!response.ok) return;

  for (const match of await response.json()) {
    const score = match.status === "confirmed"
      ? `${match.home_goals} - ${match.away_goals}`
      : "vs";
    const item = document.createElement("li");
    item.textContent = `${match.home}  ${score}  ${match.away}`;
    list.append(item);
  }
}

select.addEventListener("change", load);
load();
