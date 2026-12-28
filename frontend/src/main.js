import "./style.css";

const $ = (selector) => document.querySelector(selector);
const load = (file) => fetch(`data/${file}.json?t=${Date.now()}`, { cache: "no-store" }).then((r) => r.json()).catch(() => []);
const columns = ["pos", "nickname", "pj", "g", "e", "p", "gf", "gc", "dg", "pts"];

function el(tag, text, className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function filter() {
  const term = $("#search").value.toLowerCase();
  for (const item of document.querySelectorAll("#rows tr, .match")) {
    item.hidden = !item.textContent.toLowerCase().includes(term);
  }
}

for (const player of await load("standings")) {
  const row = $("#rows").insertRow();
  row.className = player.zona;
  for (const column of columns) row.insertCell().textContent = player[column];
}

const rounds = await Promise.all(Array.from({ length: 7 }, (_, i) => i + 1).map((n) => load(`matchday-${n}`)));
rounds.forEach((_, i) => $("#round").add(new Option(`Jornada ${i + 1}`, i)));

function showRound() {
  const matches = rounds[$("#round").value];
  $("#matches").replaceChildren(...matches.map((m) => {
    const card = el("div", "", "match");
    const score = m.status === "confirmed" ? `${m.home_goals} - ${m.away_goals}` : "VS";
    card.append(el("span", m.home), el("b", score), el("span", m.away));
    return card;
  }));
  if (!matches.length) $("#matches").append(el("p", "Aún no hay partidos."));
  filter();
}

$("#round").value = Math.max(0, rounds.findIndex((r) => r.some((m) => m.status !== "confirmed")));
$("#round").addEventListener("change", showRound);
$("#search").addEventListener("input", filter);

for (const button of document.querySelectorAll("nav button")) {
  button.addEventListener("click", () => {
    for (const other of document.querySelectorAll("nav button")) {
      other.classList.toggle("active", other === button);
      $(`#${other.dataset.view}`).hidden = other !== button;
    }
  });
}

showRound();
