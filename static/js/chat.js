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
  if (mensagem.timeout_url) {
    const link = document.createElement("a");
    link.href = mensagem.timeout_url;
    link.textContent = mensagem.autor;
    autor.append(link);
  } else {
    autor.textContent = mensagem.autor;
  }
  hora.className = "muted chat-hora";
  hora.textContent = mensagem.hora;
  texto.textContent = mensagem.texto;
  item.append(autor, " ", hora, texto, reporte);
  historico.append(item);
}

async function atualizarChat() {
  const url = new URL(sala.dataset.feed, window.location.origin);
  url.searchParams.set("apos", cursor);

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
