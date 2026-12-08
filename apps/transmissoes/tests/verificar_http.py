"""Validação HTTP/SSE com as contas fictícias de preparar_demo, em localhost."""

import json
import os
import re
import time
from concurrent.futures import ThreadPoolExecutor
from http.cookiejar import CookieJar
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import HTTPCookieProcessor, build_opener

BASE = os.environ.get("DASHCAST_HTTP_URL", "http://localhost:8000").rstrip("/")


class Sessao:
    def __init__(self, usuario):
        self.http = build_opener(HTTPCookieProcessor(CookieJar()))
        self.csrf = ""
        self.get("/contas/login/")
        self.post("/contas/login/", {"username": usuario, "password": "Dashcast123!"})

    def get(self, caminho):
        with self.http.open(BASE + caminho, timeout=10) as resposta:
            conteudo = resposta.read().decode()
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', conteudo)
        if token:
            self.csrf = token[1]
        return conteudo

    def post(self, caminho, dados=None, esperado=200):
        corpo = urlencode({"csrfmiddlewaretoken": self.csrf, **(dados or {})}).encode()
        try:
            resposta = self.http.open(BASE + caminho, corpo, timeout=10)
        except HTTPError as erro:
            resposta = erro
        with resposta:
            conteudo = resposta.read().decode()
            assert resposta.status == esperado, (
                caminho,
                resposta.status,
                re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", conteudo))[-1000:],
            )
        token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', conteudo)
        if token:
            self.csrf = token[1]
        return conteudo

    def esperar_aviso(self, trecho):
        with self.http.open(BASE + "/avisos/", timeout=10) as resposta:
            assert resposta.headers["Content-Type"] == "text/event-stream"
            fim = time.monotonic() + 12
            identificador = None
            while time.monotonic() < fim:
                linha = resposta.readline().decode()
                if linha.startswith("id: "):
                    identificador = linha[4:].strip()
                if linha.startswith("data: ") and trecho in linha:
                    self.post(f"/avisos/{identificador}/receber/", esperado=204)
                    return linha
            raise AssertionError(f"Aviso não recebido: {trecho}")


def verificar():
    dono = Sessao("demo_streamer")
    moderador = Sessao("demo_moderador")
    espectador = Sessao("demo_espectador")
    painel = re.search(r'href="(/canal/\d+/gerenciar/)"', dono.get("/canal/"))[1]
    sala = re.search(r'href="(/chat/\d+/)"', dono.get("/canal/"))[1]
    pagina_canal = dono.get(painel)
    revogar = re.search(r'action="([^"]+/revogar/)"', pagina_canal)[1]
    assert revogar.replace("revogar/", "conceder/") not in pagina_canal
    assert "Configurar modo lento" not in pagina_canal
    assert "Timeouts ativos" not in pagina_canal
    assert "Espectadores da live" in moderador.get(sala)
    print("Painéis separados e moderador fora dos candidatos: OK", flush=True)
    espectador.get(sala)
    numerado = Sessao("demo_espectador_42")
    numerado.get(sala)
    for busca in ("demo", "42", "@demo_espectador_42"):
        resposta = json.loads(dono.get(sala + "feed/?" + urlencode({"q": busca})))
        assert "@demo_espectador_42" in resposta["moderacao_html"]
    pagina_chat = dono.get(sala)
    assert "<strong>demo_espectador</strong>" in pagina_chat
    assert 'aria-label="Aplicar timeout em @demo_espectador"' in pagina_chat
    assert "icons/timeout" in pagina_chat
    assert 'class="button secondary nav-link"' in pagina_chat
    print("Busca do streamer e botão de timeout separado do nome: OK", flush=True)
    espectador.post(sala, {"texto": "Mensagem de validação HTTP"})
    feed = json.loads(dono.get(sala + "feed/"))
    mensagem = next(m for m in feed["mensagens"] if m["autor"] == "demo_espectador")
    print("Envio e feed compartilhado: OK", flush=True)

    with ThreadPoolExecutor(max_workers=1) as pool:
        aviso = pool.submit(espectador.esperar_aviso, "timeout permanente")
        espectador.get(sala + "feed/")
        moderador.post(mensagem["timeout_url"], {"minutos": ""})
        assert "timeout" in espectador.post(sala, {"texto": "Recusada"}, esperado=400)
        aviso.result(timeout=15)
    print("Timeout, recusa HTTP e aviso SSE ao destinatário: OK", flush=True)
    remover = re.search(r'action="(/timeout/\d+/remover/)"', moderador.get(sala))[1]
    moderador.post(remover)
    espectador.post(sala, {"texto": "Depois de remover"})
    print("Remoção e retomada do envio: OK", flush=True)

    slow = re.search(r'href="(/transmissao/\d+/slow/)"', moderador.get(sala))[1]
    moderador.post(slow, {"modo": "slow", "tempo_slow_minutos": "1"})
    assert not json.loads(espectador.get(sala + "feed/"))["pode_enviar"]
    assert "10 segundos" in espectador.post(sala, {"texto": "Antecipada"}, esperado=400)
    time.sleep(10.1)
    espectador.post(sala, {"texto": "Depois de 10 segundos"})
    espectador.post(sala, {"texto": "Antes de mais 10 segundos"}, esperado=400)
    moderador.post(slow, {"modo": "normal"})
    print("Modo lento, espera global, limite e desativação: OK", flush=True)

    with ThreadPoolExecutor(max_workers=1) as pool:
        aviso = pool.submit(moderador.esperar_aviso, "revogada")
        dono.post(revogar)
        aviso.result(timeout=15)
    moderador.post(slow, {"modo": "slow"}, esperado=403)
    dono.post(revogar.replace("revogar/", "conceder/"))
    print("Revogação, aviso SSE e autorização reavaliada: OK", flush=True)
    print(
        "Validação HTTP/SSE concluída; live normal e moderador restaurado.", flush=True
    )


if __name__ == "__main__":
    verificar()
