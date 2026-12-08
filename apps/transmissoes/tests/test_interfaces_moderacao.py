from datetime import timedelta
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.chat.models import Mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import (
    Aviso,
    Canal,
    Moderacao,
    Presenca,
    Seguimento,
    Timeout,
    Transmissao,
)


class InterfacesModeracaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="dono")
        cls.mod = Usuario.objects.create_user(username="mod")
        cls.alvo = Usuario.objects.create_user(username="alvo")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.live = Transmissao.objects.create(
            canal=cls.canal, nome="Live", modo="normal", tipo="normal"
        )
        Moderacao.objects.create(usuario=cls.mod, canal=cls.canal)

    def setUp(self):
        self.client.force_login(self.dono)
        self.painel = reverse("transmissoes:gerenciar", args=[self.canal.pk])
        self.sala = reverse("chat:sala", args=[self.live.pk])

    def test_seguir_e_gerenciar_moderacao_com_busca_e_recusas(self):
        self.client.force_login(self.alvo)
        seguir = reverse("transmissoes:seguir", args=[self.canal.pk])
        self.assertContains(self.client.get(reverse("transmissoes:canais")), seguir)
        self.assertEqual(self.client.get(seguir).status_code, 405)
        self.assertRedirects(
            self.client.post(seguir, {"usuario": self.dono.pk}),
            reverse("transmissoes:canais"),
        )
        self.assertEqual(Seguimento.objects.get().usuario, self.alvo)
        self.assertEqual(self.client.get(self.painel).status_code, 403)
        self.client.force_login(self.dono)
        conceder = reverse("transmissoes:conceder", args=[self.canal.pk, self.alvo.pk])
        revogar = reverse("transmissoes:revogar", args=[self.canal.pk, self.alvo.pk])
        self.assertNotContains(
            self.client.get(self.painel, {"q": "inexistente"}), conceder
        )
        self.assertContains(self.client.get(self.painel, {"q": "alvo"}), conceder)
        self.assertRedirects(self.client.post(conceder), self.painel)
        self.assertContains(
            self.client.post(conceder), "já é moderador", status_code=409
        )
        self.assertRedirects(self.client.post(revogar), self.painel)
        self.assertContains(
            self.client.post(revogar), "não é moderador", status_code=409
        )
        self.client.force_login(self.mod)
        self.assertEqual(self.client.get(self.painel).status_code, 200)
        self.assertEqual(self.client.post(conceder).status_code, 403)

    def test_sala_e_feed_renovam_presenca_e_expoem_acao_apenas_a_moderadores(self):
        self.client.force_login(self.alvo)
        self.client.get(self.sala)
        presenca = Presenca.objects.get(usuario=self.alvo)
        Mensagem.objects.create(
            transmissao=self.live, autor=self.alvo, texto="Participando"
        )
        feed = reverse("chat:feed", args=[self.live.pk])
        resposta = self.client.get(feed).json()
        self.assertIsNone(resposta["mensagens"][0]["timeout_url"])
        self.assertEqual(
            Presenca.objects.filter(usuario=self.alvo).get().pk, presenca.pk
        )
        self.client.force_login(self.mod)
        timeout = reverse("transmissoes:timeout", args=[self.live.pk, self.alvo.pk])
        self.assertContains(self.client.get(self.sala), timeout)
        self.assertEqual(
            self.client.get(feed).json()["mensagens"][0]["timeout_url"], timeout
        )

    def test_formulario_timeout_recusa_fracao_e_permite_remocao_sem_live(self):
        Presenca.objects.create(usuario=self.alvo, transmissao=self.live)
        timeout = reverse("transmissoes:timeout", args=[self.live.pk, self.alvo.pk])
        self.assertContains(self.client.get(timeout), "Permanente")
        self.assertContains(
            self.client.post(timeout, {"minutos": "1.5"}), "inteiros", status_code=400
        )
        self.assertFalse(Timeout.objects.exists())
        self.assertRedirects(self.client.post(timeout, {"minutos": ""}), self.sala)
        puni = Timeout.objects.get()
        self.assertIsNone(puni.duracao)
        self.assertContains(self.client.post(timeout, {}), "já possui", status_code=400)
        self.client.force_login(self.alvo)
        self.assertContains(
            self.client.post(self.sala, {"texto": "Recusada"}),
            "timeout",
            status_code=400,
        )
        self.assertFalse(
            self.client.get(reverse("chat:feed", args=[self.live.pk])).json()[
                "pode_enviar"
            ]
        )
        self.client.force_login(self.dono)
        self.client.post(
            reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk])
        )
        remover = reverse("transmissoes:remover_timeout", args=[puni.pk])
        self.client.force_login(self.mod)
        self.assertRedirects(self.client.post(remover), self.sala)
        self.assertContains(self.client.post(remover), "já expirou", status_code=409)

    def test_slow_interface_permissoes_e_estado_atualizado_no_feed(self):
        slow = reverse("transmissoes:slow", args=[self.live.pk])
        self.client.force_login(self.alvo)
        self.assertEqual(self.client.post(slow, {"modo": "slow"}).status_code, 403)
        self.client.force_login(self.mod)
        self.assertContains(self.client.get(slow), "Duração")
        self.assertEqual(
            self.client.post(
                slow, {"modo": "slow", "tempo_slow_minutos": "1.5"}
            ).status_code,
            400,
        )
        self.assertRedirects(
            self.client.post(slow, {"modo": "slow", "tempo_slow_minutos": "1"}),
            self.sala,
        )
        dados = self.client.get(reverse("chat:feed", args=[self.live.pk])).json()
        self.assertTrue(dados["slow"])
        self.assertFalse(dados["pode_enviar"])
        self.assertRedirects(self.client.post(slow, {"modo": "normal"}), self.sala)
        self.live.refresh_from_db()
        self.assertEqual(self.live.modo, "normal")

    def test_sse_destinatario_escape_cursor_e_reconexao(self):
        aviso = Aviso.objects.create(
            usuario=self.alvo, texto="Aviso <script>ruim</script>"
        )
        Aviso.objects.create(usuario=self.mod, texto="Privado de outro")
        self.client.force_login(self.alvo)
        url = reverse("transmissoes:avisos")
        resposta = self.client.get(url)
        self.assertEqual(resposta["Content-Type"], "text/event-stream")
        self.assertIn("no-store", resposta["Cache-Control"])
        with patch("apps.transmissoes.avisos.time.sleep"):
            quadros = list(resposta.streaming_content)
        quadro = quadros[0].decode()
        self.assertIn(f"id: {aviso.pk}", quadro)
        self.assertIn("event: aviso", quadro)
        self.assertIn("&lt;script&gt;", quadro)
        self.assertNotIn("Privado de outro", quadro)
        self.assertEqual(
            self.client.post(
                reverse("transmissoes:receber_aviso", args=[aviso.pk])
            ).status_code,
            204,
        )
        repetida = self.client.get(url, HTTP_LAST_EVENT_ID=str(aviso.pk))
        with patch("apps.transmissoes.avisos.time.sleep"):
            quadros_repetidos = list(repetida.streaming_content)
        self.assertEqual(quadros_repetidos[0].decode(), ": conectado\n\n")
        for cursor in ["invalido", "-1", "9" * 30]:
            self.assertEqual(self.client.get(url, {"apos": cursor}).status_code, 400)
        self.assertContains(self.client.get(self.sala), "sse-connect")

    def test_anonimo_csrf_e_ids_inexistentes_nao_alteram_estado(self):
        url = reverse("transmissoes:conceder", args=[self.canal.pk, self.alvo.pk])
        anonimo = Client()
        self.assertEqual(anonimo.get(reverse("transmissoes:avisos")).status_code, 302)
        protegido = Client(enforce_csrf_checks=True)
        protegido.force_login(self.dono)
        self.assertEqual(protegido.post(url).status_code, 403)
        self.assertEqual(
            self.client.post(
                reverse("transmissoes:conceder", args=[self.canal.pk, 999999])
            ).status_code,
            404,
        )
        self.assertEqual(
            self.client.get(
                reverse("transmissoes:timeout", args=[999999, self.alvo.pk])
            ).status_code,
            404,
        )

    def test_aviso_de_outro_usuario_nao_pode_ser_confirmado(self):
        aviso = Aviso.objects.create(usuario=self.alvo, texto="Só para o alvo")
        self.client.post(reverse("transmissoes:receber_aviso", args=[aviso.pk]))
        aviso.refresh_from_db()
        self.assertIsNone(aviso.recebido_em)

    def test_tela_aberta_nao_preserva_permissao_revogada_e_slow_encerrado_recusa(self):
        Presenca.objects.create(usuario=self.alvo, transmissao=self.live)
        url = reverse("transmissoes:timeout", args=[self.live.pk, self.alvo.pk])
        self.client.force_login(self.mod)
        self.assertEqual(self.client.get(url).status_code, 200)
        Moderacao.objects.filter(usuario=self.mod).delete()
        self.assertEqual(self.client.post(url, {}).status_code, 403)
        self.client.force_login(self.dono)
        self.live.encerrada_em = self.live.iniciada_em
        self.live.save()
        self.assertContains(
            self.client.post(
                reverse("transmissoes:slow", args=[self.live.pk]), {"modo": "slow"}
            ),
            "encerrada",
            status_code=400,
        )

    def test_painel_mostra_modo_normal_quando_duracao_slow_termina(self):
        self.live.modo = "slow"
        self.live.tempo_slow_minutos = 1
        self.live.iniciada_em = timezone.now() - timedelta(minutes=2)
        self.live.save()
        resposta = self.client.get(reverse("transmissoes:canal"))
        self.assertNotContains(resposta, "<dd>Slow</dd>")

    def test_moderador_encontra_painel_sem_live_e_espectador_nao_ve_atalho(self):
        self.live.encerrada_em = timezone.now()
        self.live.save()
        canais = reverse("transmissoes:canais")
        self.client.force_login(self.mod)
        self.assertContains(self.client.get(canais), self.painel)
        self.assertContains(self.client.get(self.painel), self.sala)
        self.client.force_login(self.alvo)
        self.assertNotContains(self.client.get(canais), self.painel)

    def test_canal_separa_seguidores_e_moderadores_das_acoes_da_live(self):
        Seguimento.objects.create(usuario=self.mod, canal=self.canal)
        Seguimento.objects.create(usuario=self.alvo, canal=self.canal)
        conceder_mod = reverse(
            "transmissoes:conceder", args=[self.canal.pk, self.mod.pk]
        )
        conceder_alvo = reverse(
            "transmissoes:conceder", args=[self.canal.pk, self.alvo.pk]
        )
        resposta = self.client.get(self.painel)
        self.assertContains(resposta, "Seguidores")
        self.assertContains(resposta, "Moderadores")
        self.assertContains(resposta, "@mod")
        self.assertContains(resposta, conceder_alvo)
        self.assertNotContains(resposta, conceder_mod)
        self.assertNotIn(self.mod.pk, resposta.context["candidatos"])
        for texto in [
            "Participantes da live",
            "Timeouts ativos",
            "Configurar modo lento",
        ]:
            self.assertNotContains(resposta, texto)
        self.client.post(conceder_alvo)
        self.assertNotContains(self.client.get(self.painel), conceder_alvo)
        self.client.post(
            reverse("transmissoes:revogar", args=[self.canal.pk, self.alvo.pk])
        )
        self.assertContains(self.client.get(self.painel), conceder_alvo)

    def test_chat_mostra_espectadores_e_timeouts_apenas_a_moderadores(self):
        Presenca.objects.create(usuario=self.alvo, transmissao=self.live)
        puni = Timeout.objects.create(usuario=self.alvo, canal=self.canal)
        remover = reverse("transmissoes:remover_timeout", args=[puni.pk])
        slow = reverse("transmissoes:slow", args=[self.live.pk])
        self.client.force_login(self.mod)
        resposta = self.client.get(self.sala)
        self.assertContains(resposta, "Espectadores da live")
        self.assertContains(resposta, remover)
        self.assertContains(resposta, slow)
        self.assertNotContains(resposta, "Conceder moderação")
        self.client.force_login(self.alvo)
        resposta = self.client.get(self.sala)
        self.assertNotContains(resposta, remover)
        self.assertNotContains(resposta, slow)

    def test_busca_no_chat_e_feed_respeita_presenca_e_permissao_atual(self):
        outro = Usuario.objects.create_user(username="outro_participante")
        Presenca.objects.create(usuario=self.alvo, transmissao=self.live)
        Presenca.objects.create(usuario=outro, transmissao=self.live)
        self.client.force_login(self.mod)
        resposta = self.client.get(self.sala, {"q": "alvo"})
        self.assertContains(resposta, "@alvo")
        self.assertNotContains(resposta, "@outro_participante")
        feed = reverse("chat:feed", args=[self.live.pk])
        dados = self.client.get(feed, {"q": "outro"}).json()
        self.assertIn("@outro_participante", dados["moderacao_html"])
        self.assertNotIn("@alvo", dados["moderacao_html"])
        Presenca.objects.filter(usuario=outro).update(
            ultima_confirmacao=timezone.now() - timedelta(seconds=6)
        )
        self.assertNotIn(
            "@outro_participante", self.client.get(feed).json()["moderacao_html"]
        )
        Moderacao.objects.filter(usuario=self.mod, canal=self.canal).delete()
        self.assertIsNone(self.client.get(feed).json()["moderacao_html"])

    def test_streamer_busca_espectador_presente_por_prefixo_numero_e_nome(self):
        espectador = Usuario.objects.create_user(
            username="demo_espectador_42", nome_completo="Camila Santos"
        )
        Presenca.objects.create(usuario=espectador, transmissao=self.live)
        feed = reverse("chat:feed", args=[self.live.pk])
        for busca in ["demo", "42", "Camila", "@demo_espectador_42"]:
            with self.subTest(busca=busca):
                resposta = self.client.get(self.sala, {"q": busca})
                self.assertContains(resposta, "@demo_espectador_42")
                self.assertIn(
                    "@demo_espectador_42",
                    self.client.get(feed, {"q": busca}).json()["moderacao_html"],
                )

    def test_timeout_tem_acao_com_icone_separada_do_nome_do_autor(self):
        Presenca.objects.create(usuario=self.alvo, transmissao=self.live)
        Mensagem.objects.create(transmissao=self.live, autor=self.alvo, texto="Olá")
        resposta = self.client.get(self.sala)
        self.assertInHTML("<strong>alvo</strong>", resposta.content.decode())
        self.assertContains(resposta, 'aria-label="Aplicar timeout em @alvo"')
        self.assertContains(resposta, "icons/timeout")
