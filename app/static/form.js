const form = document.querySelector("form");
const text = document.querySelector("#text");
const progress = document.querySelector("#progress");
const result = document.querySelector("#result");
const review = document.querySelector(".primary");
const count = document.querySelector("#count");

function edited() {
  count.textContent = text.value.length + " / " + text.maxLength;
  if (result.querySelector(".status")) {
    progress.textContent = "El texto cambió. Revisa las medidas de nuevo.";
    result.classList.add("previous");
  }
  document.querySelector("#error")?.remove();
}
text.addEventListener("input", edited);
document.querySelectorAll("[data-example]").forEach(button => {
  button.addEventListener("click", () => {
    text.value = button.dataset.example;
    edited();
    text.focus();
  });
});
form.addEventListener("submit", () => {
  review.disabled = true;
  review.querySelector("span").textContent = "Revisando…";
  progress.textContent = "El modelo local está leyendo el mensaje. Puede tardar unos segundos.";
  form.setAttribute("aria-busy", "true");
  text.readOnly = true;
  form.querySelectorAll("[data-example]").forEach(button => button.disabled = true);
});
if (result.querySelector(".status")) result.focus({preventScroll: window.innerWidth > 820});
window.addEventListener("pageshow", event => {
  if (!event.persisted) return;
  form.querySelectorAll("button").forEach(button => button.disabled = false);
  text.readOnly = false;
  form.removeAttribute("aria-busy");
  review.querySelector("span").textContent = "Revisar medidas";
  progress.textContent = "Puedes editar el texto y repetir la revisión.";
});
