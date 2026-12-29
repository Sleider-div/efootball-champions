import "./style.css";

const $ = (selector) => document.querySelector(selector);
const load = (file) =>
  fetch(`data/${file}.json?t=${Date.now()}`, { cache: "no-store" })
    .then((r) => r.json())
    .catch(() => []);

function el(tag, text, className = "") {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = className;
  return node;
}

function getPhase(pos) {
  if (pos <= 4) {
    return { name: "DIRECTO A CUARTOS", className: "direct" };
  }

  if (pos <= 8) {
    return { name: "OCTAVOS DE FINAL", className: "octavos" };
  }

  if (pos <= 16) {
    return { name: "PLAYOFFS", className: "playoffs" };
  }

  return { name: "ELIMINADO", className: "eliminado" };
}

function filter() {
  const search = $("#search");
  if (!search) return;

  const term = search.value.toLowerCase();

  for (const item of document.querySelectorAll("#rows tr, .match")) {
    item.hidden = !item.textContent.toLowerCase().includes(term);
  }
}

// Construir encabezado de clasificación
const headerRow = $("table thead tr");

if (headerRow && !headerRow.querySelector(".phase-heading")) {
  const heading = el("th", "FASE", "phase-heading");
  headerRow.insertBefore(heading, headerRow.children[2] || null);
}

// Construir tabla de posiciones
const players = await load("standings");

for (const player of players) {
  const row = $("#rows").insertRow();
  const phase = getPhase(Number(player.pos));

  row.className = phase.className;

  row.insertCell().textContent = player.pos;
  row.insertCell().textContent = player.nickname;

  const phaseCell = row.insertCell();
  phaseCell.className = "phase-cell";
  phaseCell.append(el("span", phase.name, `phase-badge ${phase.className}`));

  for (const column of ["pj", "g", "e", "p", "gf", "gc", "dg", "pts"]) {
    row.insertCell().textContent = player[column];
  }
}

// Cargar jornadas
const rounds = await Promise.all(
  Array.from({ length: 7 }, (_, i) => i + 1).map((n) => load(`matchday-${n}`))
);

rounds.forEach((_, i) => {
  $("#round").add(new Option(`Jornada ${i + 1}`, i));
});

function showRound() {
  const matches = rounds[$("#round").value];

  $("#matches").replaceChildren(
    ...matches.map((match) => {
      const card = el("div", "", "match");
      const score =
        match.status === "confirmed"
          ? `${match.home_goals} - ${match.away_goals}`
          : "VS";

      card.append(
        el("span", match.home),
        el("b", score),
        el("span", match.away)
      );

      return card;
    })
  );

  if (!matches.length) {
    $("#matches").append(el("p", "Aún no hay partidos."));
  }

  filter();
}

$("#round").value = Math.max(
  0,
  rounds.findIndex((r) => r.some((m) => m.status !== "confirmed"))
);

$("#round").addEventListener("change", showRound);

if ($("#search")) {
  $("#search").addEventListener("input", filter);
}

// Navegación
for (const button of document.querySelectorAll("nav button")) {
  button.addEventListener("click", () => {
    for (const other of document.querySelectorAll("nav button")) {
      other.classList.toggle("active", other === button);
      $(`#${other.dataset.view}`).hidden = other !== button;
    }
  });
}

showRound();
import "./finals.js";
import "./search.js";
import "./extra.js";
