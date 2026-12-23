import "./style.css";

const columns = ["pos", "nickname", "pj", "g", "e", "p", "gf", "gc", "dg", "pts"];
const message = document.querySelector("#message");

try {
  const response = await fetch("/api/tournaments/1/standings");
  if (!response.ok) throw new Error(response.status);

  for (const player of await response.json()) {
    const row = document.querySelector("#rows").insertRow();
    row.className = player.zona;
    for (const column of columns) row.insertCell().textContent = player[column];
  }
  message.textContent = "Verde: clasificado · Amarillo: playoffs · Rojo: eliminado";
} catch (error) {
  message.textContent = "No se pudo cargar la clasificación.";
  console.error(error);
}
import "./matchdays.js";
