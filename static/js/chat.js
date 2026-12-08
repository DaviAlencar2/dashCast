const sala = document.querySelector("[data-feed]");
const historico = sala.querySelector(".chat-mensagens");
const aviso = sala.querySelector("[data-chat-status]");
const modeloReporte = sala.querySelector("[data-modelo-reporte]");
let cursor = historico.lastElementChild?.dataset.mensagem ?? "0";

function exibirMensagem(mensagem) {
  const item = document.createElement("li");
  const autor = document.createElement("strong");
  const hora = document.createElement("span");
  const texto = document.createElement("p");
  const reporte = modeloReporte.content.cloneNode(true);

  item.id = `mensagem-${mensagem.id}`;
  reporte.querySelector("form").action = mensagem.reporte_url;
  autor.textContent = mensagem.autor;
  hora.className = "muted chat-hora";
  hora.textContent = mensagem.hora;
  texto.textContent = mensagem.texto;
  item.append(autor, " ", hora);
  if (mensagem.timeout_url) {
    const acao = document.createElement("a");
    const icone = document.createElement("img");
    acao.className = "timeout-action";
    acao.href = mensagem.timeout_url;
    acao.dataset.acaoModeracao = `timeout:${mensagem.autor_id}`;
    acao.setAttribute("aria-label", `Aplicar timeout em @${mensagem.autor}`);
    acao.title = `Aplicar timeout em @${mensagem.autor}`;
    icone.src = sala.dataset.timeoutIcon;
    icone.alt = "";
    icone.width = icone.height = 18;
    icone.setAttribute("aria-hidden", "true");
    acao.append(icone);
    item.append(" ", acao);
  }
  item.append(texto, reporte);
  historico.append(item);
}

async function atualizarChat() {
  const url = new URL(sala.dataset.feed, window.location.origin);
  url.searchParams.set("apos", cursor);
  url.searchParams.set("q", document.querySelector("[data-busca-espectador]").value);

  try {
    const resposta = await fetch(url);
    if (resposta.redirected) {
      aviso.textContent = "Sua sessão expirou. Recarregue a página para entrar.";
      return;
    }
    if (!resposta.ok) {
      throw new Error(`Feed indisponível (${resposta.status})`);
    }

    const feed = await resposta.json();
    aviso.textContent = feed.motivo ?? "";
    const controles = sala.querySelector("[data-chat-controles]");
    if (controles) controles.disabled = !feed.pode_enviar;
    document.querySelector("[data-chat-modo]").textContent = feed.slow
      ? "Modo lento: 10 segundos entre mensagens" : "Modo normal";
    const painel = document.querySelector("[data-moderacao-live]");
    painel.hidden = feed.moderacao_html === null;
    document.querySelector("[data-chat-layout]").classList.toggle("com-moderacao", !painel.hidden);
    const conteudo = painel.querySelector("[data-moderacao-conteudo]");
    const topo = conteudo.querySelector("[data-espectadores]")?.scrollTop ?? 0;
    const acao = conteudo.contains(document.activeElement)
      ? document.activeElement.dataset.acaoModeracao : null;
    conteudo.innerHTML = feed.moderacao_html ?? "";
    const espectadores = conteudo.querySelector("[data-espectadores]");
    if (espectadores) espectadores.scrollTop = topo;
    if (acao) conteudo.querySelector(`[data-acao-moderacao="${CSS.escape(acao)}"]`)?.focus({ preventScroll: true });
    for (const mensagem of feed.mensagens) {
      historico.querySelector("[data-chat-vazio]")?.remove();
      exibirMensagem(mensagem);
      cursor = mensagem.id;
    }
    if (!feed.ativa) {
      aviso.textContent = "A transmissão foi encerrada. O chat está disponível para leitura.";
      controles?.closest("form")?.remove();
      return;
    }
  } catch {
    // A próxima consulta usa o mesmo cursor se a rede estiver indisponível.
  }

  window.setTimeout(atualizarChat, 2000);
}

window.setTimeout(atualizarChat, 2000);
