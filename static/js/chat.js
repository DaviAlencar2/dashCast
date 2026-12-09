const layout = document.querySelector("[data-chat-layout]");
const painel = layout.querySelector("[data-moderacao-live]");
const conteudo = painel.querySelector("[data-moderacao-conteudo]");
let topoEspectadores = 0;
let acaoEmFoco = null;

document.body.addEventListener("htmx:oobBeforeSwap", ({ detail }) => {
  if (detail.target !== conteudo) return;

  topoEspectadores = conteudo.querySelector("[data-espectadores]")?.scrollTop ?? 0;
  const foco = document.activeElement;
  acaoEmFoco = conteudo.contains(foco) ? foco.dataset.acaoModeracao : null;
});

function atualizarChat({ detail }) {
  if (detail.target.id === "chat-excluidas") {
    const ids = document.getElementById("chat-excluidas").value;
    for (const id of ids.split(" ")) {
      document.getElementById(`mensagem-${id}`)?.remove();
    }
  }

  if (detail.target === conteudo) {
    const espectadores = conteudo.querySelector("[data-espectadores]");
    if (espectadores) espectadores.scrollTop = topoEspectadores;
    if (acaoEmFoco) {
      conteudo.querySelector(`[data-acao-moderacao="${CSS.escape(acaoEmFoco)}"]`)
        ?.focus({ preventScroll: true });
    }
  }

  if (detail.target.id === "chat-status") {
    const estado = document.getElementById("chat-status").dataset;
    const controles = layout.querySelector("[data-chat-controles]");
    if (controles) controles.disabled = estado.podeEnviar !== "true";
    painel.hidden = estado.podeModerar !== "true";
    layout.classList.toggle("com-moderacao", !painel.hidden);
  }
}

document.body.addEventListener("htmx:oobAfterSwap", atualizarChat);
