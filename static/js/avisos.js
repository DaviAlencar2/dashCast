const avisos = document.querySelector("#avisos");
const chaveAvisos = `dashcast:avisos:${avisos.dataset.usuario}`;
let recebidos = new Set();
try {
  recebidos = new Set(JSON.parse(localStorage.getItem(chaveAvisos) ?? "[]"));
} catch { /* Armazenamento indisponível: manter a deduplicação desta página. */ }

function confirmarAviso(id) {
  const csrf = document.querySelector("[name=csrfmiddlewaretoken]")?.value;
  fetch(`${avisos.getAttribute("sse-connect")}${id}/receber/`, {
    method: "POST", headers: { "X-CSRFToken": csrf },
  }).catch(() => { /* Sem recibo, o servidor reenviará na reconexão. */ });
}

document.body.addEventListener("htmx:sseBeforeMessage", (evento) => {
  const id = evento.detail.lastEventId;
  if (recebidos.has(id)) {
    evento.preventDefault();
    confirmarAviso(id);
  }
});

document.body.addEventListener("htmx:sseMessage", (evento) => {
  const id = evento.detail.lastEventId;
  recebidos.add(id);
  try {
    localStorage.setItem(chaveAvisos, JSON.stringify([...recebidos].slice(-1000)));
  } catch { /* A confirmação no servidor também evita repetição após recarregar. */ }
  confirmarAviso(id);
  const item = avisos.querySelector(`[data-aviso="${id}"]`);
  if (item) window.setTimeout(() => item.remove(), 10000);
});

avisos.addEventListener("click", (evento) => {
  if (evento.target.closest("[data-fechar-aviso]")) evento.target.closest(".toast").remove();
});
