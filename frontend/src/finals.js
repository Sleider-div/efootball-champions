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
  const name = (pos) => table[pos - 1]?.nickname ?? "Libre";
  if (!data.length) document.querySelector("#champion").textContent = "Cruces provisionales según la tabla actual";
  return [
    ...[[9, 16], [12, 13], [10, 15], [11, 14]].map(([a, b]) => ({ round: 0, home: name(a), away: name(b) })),
    ...[8, 5, 7, 6].map((pos, i) => ({ round: 1, home: name(pos), away: `Ganador play-off ${i + 1}` })),
    ...[1, 4, 2, 3].map((pos, i) => ({ round: 2, home: name(pos), away: `Ganador octavos ${i + 1}` })),
    { round: 3 }, { round: 3 }, { round: 4 },
  ];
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
    const score = (a, b, total) => (b == null ? a ?? total : `${a ?? "-"} · ${b} = ${total ?? "?"}`);
    for (const [name, goals] of [[m.home, score(m.leg1_home, m.leg2_home, m.home_goals)],
                                 [m.away, score(m.leg1_away, m.leg2_away, m.away_goals)]]) {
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
