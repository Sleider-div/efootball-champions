const titles = ["Play-off", "Octavos", "Cuartos", "Semifinal", "Final"];
const sizes = [5, 8, 4, 2, 1];
const data = await fetch(`data/finals.json?t=${Date.now()}`, { cache: "no-store" })
  .then((r) => r.json()).catch(() => []);

function el(tag, className, text = "") {
  const node = document.createElement(tag);
  node.className = className;
  node.textContent = text;
  return node;
}

titles.forEach((title, round) => {
  const matches = data.length ? data.filter((m) => m.round === round) : Array(sizes[round]).fill({});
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
