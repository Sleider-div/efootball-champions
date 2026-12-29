const get = (file) => fetch(`data/${file}?t=${Date.now()}`, { cache: "no-store" });
const json = (file) => get(file).then((r) => r.json()).catch(() => []);
const el = (tag, text = "", className = "") =>
  Object.assign(document.createElement(tag), { textContent: text, className });
const input = document.querySelector("#search");

// Última actualización y compartir
const bar = el("div", "", "bar");
const updated = el("small");
const share = el("button", "📤 Compartir");
bar.append(updated, share);
document.querySelector("nav").before(bar);

share.addEventListener("click", () => {
  const data = { title: "eFootball Champions", text: "Mira la tabla del torneo", url: location.href };
  if (navigator.share) navigator.share(data).catch(() => {});
  else window.open(`https://wa.me/?text=${encodeURIComponent(`${data.text}: ${data.url}`)}`, "_blank");
});

get("updated.txt").then(async (r) => {
  const date = new Date((await r.text()).trim());
  if (r.ok && !isNaN(date)) updated.textContent = `Actualizado: ${date.toLocaleString("es-CO")}`;
});

// Mi camino
const path = el("div", "", "panel");
path.hidden = true;
input.after(path);
const rounds = await Promise.all([1, 2, 3, 4, 5, 6, 7, 8].map((n) => json(`matchday-${n}.json`)));

function showPath() {
  const term = input.value.trim().toLowerCase();
  const all = rounds.flatMap((list, i) => list.map((m) => ({ ...m, round: i + 1 })));
  const names = [...new Set(all.flatMap((m) => [m.home, m.away]))]
    .filter((name) => name.toLowerCase().includes(term));
  path.hidden = term.length < 3 || names.length !== 1;
  if (path.hidden) return;

  const [me] = names;
  path.replaceChildren(el("h3", `Camino de ${me}`));
  for (const m of all.filter((m) => m.home === me || m.away === me)) {
    const home = m.home === me;
    const mine = home ? m.home_goals : m.away_goals;
    const theirs = home ? m.away_goals : m.home_goals;
    const result = m.status !== "confirmed" ? "⏳ Pendiente"
      : `${mine > theirs ? "✅" : mine < theirs ? "❌" : "🟰"} ${mine} - ${theirs}`;
    path.append(el("p", `J${m.round} · vs ${home ? m.away : m.home} · ${result}`));
  }
}
input.addEventListener("input", showPath);

// Tabla de honor
const honor = el("div", "", "panel");
honor.append(el("h3", "🏆 Tabla de honor"));
const champions = await json("champions.json");
for (const c of champions) honor.append(el("p", `${c.season ?? ""} · ${c.name}`));
if (!champions.length) honor.append(el("p", "El primer campeón está por definirse."));
document.querySelector("main").append(honor);
