const titles = ["Play-off", "Octavos", "Cuartos", "Semifinal", "Final"];
const data = await fetch(`data/finals.json?t=${Date.now()}`, { cache: "no-store" })
  .then((r) => r.json()).catch(() => []);

function el(tag, className, text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

async function preview() {
  const table = await fetch(`data/standings.json?t=${Date.now()}`, { cache: "no-store" })
    .then((r) => r.json()).catch(() => []);
  if (!table.length) return [];
  const n = Math.min(table.length, 24);
  const ties = Math.max(0, n - 16);
  const direct = 16 - ties;
  const name = (pos) => table[pos - 1]?.nickname ?? "Libre";
  const playoffs = Array.from({ length: ties }, (_, i) =>
    ({ round: 0, home: name(direct + 1 + i), away: name(n - i) }));
  const order = [1, 16, 8, 9, 4, 13, 5, 12, 2, 15, 7, 10, 3, 14, 6, 11];
  const seed = (s) => (ties && s > direct ? `Ganador play-off ${s - direct}` : name(s));
  const octavos = Array.from({ length: 8 }, (_, k) =>
    ({ round: 1, home: seed(order[2 * k]), away: seed(order[2 * k + 1]) }));
  const rest = [2, 3, 4].flatMap((round) => Array.from({ length: 2 ** (4 - round) }, () => ({ round })));
  if (!data.length) document.querySelector("#champion").textContent = "Cruces provisionales según la tabla actual";
  return [...playoffs, ...octavos, ...rest];
}

const bracket = data.length ? data : await preview();

titles.forEach((title, round) => {
  const matches = bracket.filter((m) => m.round === round);
  if (!matches.length) return;
  const column = el("div", "column");
  column.append(el("h3", "", title));
  const body = el("div", "ties");
  for (const m of matches) {
    const tie = el("div", "tie");
    for (const [name, goals] of [[m.home, m.home_goals], [m.away, m.away_goals]]) {
      const row = el("div", name && name === m.winner ? "team win" : "team");
      row.append(el("span", "", name ?? "Por definir"), el("b", "", goals ?? ""));
      tie.append(row);
    }
    body.append(tie);
  }
  column.append(body);
  document.querySelector("#bracket").append(column);
});

const champion = data.find((m) => m.round === 4)?.winner;
if (champion) document.querySelector("#champion").textContent = `🏆 Campeón: ${champion}`;
