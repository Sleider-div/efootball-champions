let input = document.querySelector("#search");
if (!input) {
  input = Object.assign(document.createElement("input"), { id: "search", type: "search" });
  document.querySelector("nav").after(input);
}
input.placeholder = "🔍 Busca tu nombre";
input.hidden = false;

function search() {
  const term = input.value.trim().toLowerCase();
  const found = (node) => node.textContent.toLowerCase().includes(term);
  document.querySelectorAll("#rows tr, .match").forEach((node) => (node.hidden = !found(node)));
  document.querySelectorAll(".tie").forEach((node) => node.classList.toggle("found", term !== "" && found(node)));
}

input.addEventListener("input", search);
document.addEventListener("change", search);
