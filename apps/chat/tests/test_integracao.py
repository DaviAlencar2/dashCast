from datetime import timedelta
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.chat.models import Assinatura, Mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import Canal, Transmissao


class ChatTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="streamer")
        cls.espectador = Usuario.objects.create_user(username="espectador")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.live = Transmissao.objects.create(
            nome="Sessão", canal=cls.canal, modo="normal", tipo="normal"
        )

    def setUp(self):
        self.client.force_login(self.espectador)
        self.sala = reverse("chat:sala", args=[self.live.pk])
        self.feed = reverse("chat:feed", args=[self.live.pk])

    def test_duas_sessoes_compartilham_feed_da_mesma_live(self):
        segundo = Client()
        segundo.force_login(self.dono)
        self.assertContains(segundo.get(self.sala), "Nenhuma mensagem ainda.")
        response = self.client.post(
            self.sala, {"texto": "Olá, pessoal!", "autor": self.dono.pk}
        )
        self.assertRedirects(response, self.sala)

        mensagem = Mensagem.objects.get()
        feed = segundo.get(self.feed)
        self.assertEqual(feed.json()["mensagens"][0]["texto"], "Olá, pessoal!")
        self.assertEqual(feed.json()["mensagens"][0]["autor"], self.espectador.username)
        self.assertEqual(
            segundo.get(self.feed, {"apos": mensagem.pk}).json()["mensagens"], []
        )
        self.assertEqual(segundo.get(self.feed, {"apos": "inválido"}).status_code, 400)

    def test_chat_esta_na_navegacao_e_no_painel_da_transmissao(self):
        lista = self.client.get(reverse("chat:ao_vivo"))
        self.assertContains(lista, self.sala)
        self.client.force_login(self.dono)
        painel = self.client.get(reverse("transmissoes:canal"))
        self.assertContains(painel, self.sala)

    def test_encerramento_pela_interface_congela_feed_e_preserva_historico(self):
        self.client.post(self.sala, {"texto": "Antes de encerrar"})
        streamer = Client()
        streamer.force_login(self.dono)
        url = reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk])
        self.assertRedirects(streamer.post(url), reverse("transmissoes:canal"))

        self.assertNotContains(self.client.get(reverse("chat:ao_vivo")), self.sala)
        self.assertFalse(self.client.get(self.feed).json()["ativa"])
        self.assertContains(self.client.get(self.sala), "Antes de encerrar")
        self.assertContains(streamer.get(reverse("transmissoes:canal")), self.sala)
        resposta = self.client.post(self.sala, {"texto": "Depois de encerrar"})
        self.assertContains(resposta, "A transmissão foi encerrada", status_code=400)
        self.assertEqual(Mensagem.objects.count(), 1)

        nova = Transmissao.objects.create(
            nome="Nova", canal=self.canal, modo="normal", tipo="normal"
        )
        self.assertEqual(
            self.client.get(reverse("chat:feed", args=[nova.pk])).json()["mensagens"],
            [],
        )

    def test_chat_restrito_recusa_post_direto_e_aceita_assinante(self):
        self.live.tipo = Transmissao.Tipo.ASSINANTES
        self.live.save(update_fields=["tipo"])

        self.assertContains(self.client.get(self.sala), "assinantes ativos")
        resposta = self.client.post(self.sala, {"texto": "Recusada"})
        self.assertContains(resposta, "assinantes ativos", status_code=400)
        self.assertFalse(Mensagem.objects.exists())
        Assinatura.objects.create(
            canal=self.canal, usuario=self.espectador, status=Assinatura.Status.ATIVA
        )
        self.assertRedirects(
            self.client.post(self.sala, {"texto": "Aceita"}), self.sala
        )
        self.assertEqual(Mensagem.objects.get().texto, "Aceita")

    def test_anonimo_e_post_sem_csrf_nao_enviam_mensagem(self):
        anonimo = Client()
        login = reverse("contas:login")
        self.assertRedirects(anonimo.get(self.feed), f"{login}?next={self.feed}")
        self.assertRedirects(
            anonimo.post(self.sala, {"texto": "Olá"}), f"{login}?next={self.sala}"
        )
        protegido = Client(enforce_csrf_checks=True)
        protegido.force_login(self.espectador)
        self.assertEqual(protegido.post(self.sala, {"texto": "Olá"}).status_code, 403)
        self.assertFalse(Mensagem.objects.exists())

    def test_texto_em_branco_e_recusado(self):
        resposta = self.client.post(self.sala, {"texto": "  "})
        self.assertContains(resposta, "Escreva uma mensagem", status_code=400)
        self.assertFalse(Mensagem.objects.exists())

    def test_super_chats_aparecem_no_feed_antes_de_entrar_no_carrossel(self):
        self.live.limite_super_chats_nao_assinante = 5
        self.live.save(update_fields=["limite_super_chats_nao_assinante"])
        outro_espectador = Client()
        outro_espectador.force_login(self.dono)
        inicio = timezone.now()
        for numero, segundos in enumerate((0, 5, 10, 12, 15), start=1):
            with patch(
                "django.utils.timezone.now",
                return_value=inicio + timedelta(seconds=segundos),
            ):
                resposta = self.client.post(
                    self.sala, {"texto": f"Destaque {numero}", "tipo": "super_chat"}
                )
                self.assertRedirects(resposta, self.sala, fetch_redirect_response=False)

        cursor = Mensagem.objects.last().pk
        with patch(
            "django.utils.timezone.now", return_value=inicio + timedelta(seconds=29)
        ):
            sala = outro_espectador.get(self.sala)
            self.assertContains(sala, 'class="chat-mensagem-super"', count=5)
            html = sala.content.decode()
            feed = html[html.index('id="chat-mensagens"') :]
            self.assertLess(feed.index("Destaque 3"), feed.index("Destaque 4"))
            resposta = outro_espectador.get(
                self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
            )
            self.assertContains(resposta, 'id="chat-carrossel"')
            for numero in (1, 2, 3):
                self.assertContains(resposta, f"Destaque {numero}", count=1)
            self.assertNotContains(resposta, "Destaque 4")
            self.assertNotContains(resposta, "Destaque 5")

        with patch(
            "django.utils.timezone.now", return_value=inicio + timedelta(seconds=30)
        ):
            for navegador in (self.client, outro_espectador):
                resposta = navegador.get(
                    self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
                )
                for numero in (2, 3, 4):
                    self.assertContains(resposta, f"Destaque {numero}", count=1)
                self.assertNotContains(resposta, "Destaque 1")
                self.assertNotContains(resposta, "Destaque 5")

        with patch(
            "django.utils.timezone.now", return_value=inicio + timedelta(seconds=59)
        ):
            resposta = outro_espectador.get(
                self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
            )
            self.assertContains(resposta, "Destaque 4", count=1)
            self.assertContains(resposta, "Destaque 5", count=1)
        with patch(
            "django.utils.timezone.now", return_value=inicio + timedelta(seconds=60)
        ):
            resposta = outro_espectador.get(
                self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
            )
            self.assertNotContains(resposta, "Destaque 4")
            self.assertContains(resposta, "Destaque 5", count=1)
            self.assertContains(outro_espectador.get(self.sala), "Destaque 4", count=1)

    def test_super_chat_respeita_a_assinatura_da_sala(self):
        self.live.tipo = Transmissao.Tipo.ASSINANTES
        self.live.save(update_fields=["tipo"])
        dados = {"texto": "Super Chat de assinante", "tipo": "super_chat"}
        resposta = self.client.post(self.sala, dados)
        self.assertContains(resposta, "assinantes ativos", status_code=400)
        self.assertFalse(Mensagem.objects.exists())

        Assinatura.objects.create(
            canal=self.canal, usuario=self.espectador, status=Assinatura.Status.ATIVA
        )
        self.assertRedirects(self.client.post(self.sala, dados), self.sala)
        self.assertContains(self.client.get(self.sala), dados["texto"], count=2)

    def test_super_chat_respeita_os_dez_segundos_do_modo_lento(self):
        agora = timezone.now()
        self.live.modo = Transmissao.Modo.SLOW
        self.live.tempo_slow_minutos = 1
        self.live.iniciada_em = agora - timedelta(seconds=20)
        self.live.limite_super_chats_nao_assinante = 3
        self.live.save()

        dados = {"texto": "Um Super Chat", "tipo": "super_chat"}
        with patch("django.utils.timezone.now", return_value=agora):
            self.assertRedirects(self.client.post(self.sala, dados), self.sala)
        with patch(
            "django.utils.timezone.now", return_value=agora + timedelta(seconds=9)
        ):
            resposta = self.client.post(self.sala, dados)
            self.assertContains(resposta, "aguarde 10 segundos", status_code=400)
        with patch(
            "django.utils.timezone.now", return_value=agora + timedelta(seconds=10)
        ):
            self.assertRedirects(self.client.post(self.sala, dados), self.sala)
        self.assertEqual(self.live.mensagens.count(), 2)

    def test_feed_htmx_atualiza_carrossel_e_painel_de_moderacao(self):
        self.client.post(
            self.sala, {"texto": "Destaque no painel", "tipo": "super_chat"}
        )
        dono = Client()
        dono.force_login(self.dono)
        resposta = dono.get(self.feed, headers={"HX-Request": "true"})
        self.assertContains(resposta, "Destaque no painel", count=2)
        self.assertContains(resposta, "Configurar modo lento")
        self.assertContains(resposta, 'class="timeout-action"')

        resposta = self.client.get(self.feed, headers={"HX-Request": "true"})
        self.assertContains(resposta, "Destaque no painel", count=2)
        self.assertNotContains(resposta, "Configurar modo lento")
        self.assertNotContains(resposta, 'class="timeout-action"')

    def test_limites_padrao_contam_por_pessoa_e_assinatura_do_canal(self):
        outro_canal = Canal.objects.create(
            nome="Outro canal", dono=Usuario.objects.create_user(username="outro_dono")
        )
        Assinatura.objects.create(
            canal=outro_canal, usuario=self.espectador, status=Assinatura.Status.ATIVA
        )
        assinante = Usuario.objects.create_user(username="assinante")
        Assinatura.objects.create(
            canal=self.canal, usuario=assinante, status=Assinatura.Status.ATIVA
        )
        cliente_assinante = Client()
        cliente_assinante.force_login(assinante)

        for cliente, limite in ((self.client, 1), (cliente_assinante, 2)):
            with self.subTest(limite=limite):
                self.assertRedirects(
                    cliente.post(self.sala, {"texto": "Mensagem comum"}), self.sala
                )
                for _ in range(limite):
                    self.assertRedirects(
                        cliente.post(
                            self.sala, {"texto": "Destaque", "tipo": "super_chat"}
                        ),
                        self.sala,
                    )
                resposta = cliente.post(
                    self.sala, {"texto": "Tentativa extra", "tipo": "super_chat"}
                )
                self.assertContains(resposta, "limite de Super Chats", status_code=400)
                self.assertRedirects(
                    cliente.post(self.sala, {"texto": "Outra mensagem comum"}),
                    self.sala,
                )

        self.assertEqual(
            Mensagem.objects.filter(destaque_inicio__isnull=False).count(), 3
        )
        self.assertFalse(Mensagem.objects.filter(texto="Tentativa extra").exists())

    def test_limite_conta_destaque_expirado_e_recomeca_em_outra_live(self):
        dados = {"texto": "Super Chat", "tipo": "super_chat"}
        self.assertRedirects(self.client.post(self.sala, dados), self.sala)
        apos_expirar = timezone.now() + timedelta(seconds=31)
        with patch("django.utils.timezone.now", return_value=apos_expirar):
            self.assertContains(
                self.client.post(self.sala, dados),
                "limite de Super Chats",
                status_code=400,
            )

        dono = Client()
        dono.force_login(self.dono)
        dono.post(reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk]))
        nova = Transmissao.objects.create(
            nome="Nova", canal=self.canal, modo="normal", tipo="normal"
        )
        nova_sala = reverse("chat:sala", args=[nova.pk])
        self.assertRedirects(self.client.post(nova_sala, dados), nova_sala)

    def test_limites_personalizados_controlam_os_envios(self):
        dono = Client()
        dono.force_login(self.dono)
        dono.post(reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk]))
        dono.post(
            reverse("transmissoes:iniciar", args=[self.canal.pk]),
            {
                "nome": "Live com limites",
                "modo": "normal",
                "tipo": "normal",
                "limite_super_chats_nao_assinante": "0",
                "limite_super_chats_assinante": "4",
            },
        )
        live = Transmissao.objects.get(encerrada_em__isnull=True)
        sala = reverse("chat:sala", args=[live.pk])
        dados = {"texto": "Super Chat", "tipo": "super_chat"}
        self.assertContains(
            self.client.post(sala, dados), "limite de Super Chats", status_code=400
        )

        Assinatura.objects.create(
            canal=self.canal, usuario=self.espectador, status=Assinatura.Status.ATIVA
        )
        for _ in range(4):
            self.assertRedirects(self.client.post(sala, dados), sala)
        self.assertContains(
            self.client.post(sala, dados), "limite de Super Chats", status_code=400
        )
        self.assertEqual(live.mensagens.count(), 4)

    def test_htmx_atualiza_so_mensagens_novas_e_encerra_o_carrossel(self):
        self.client.post(self.sala, {"texto": "Mensagem anterior"})
        cursor = Mensagem.objects.get().pk
        self.client.post(self.sala, {"texto": "Novo Super Chat", "tipo": "super_chat"})
        ultimo = Mensagem.objects.last().pk
        resposta = self.client.get(
            self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
        )
        self.assertContains(resposta, 'hx-swap-oob="beforeend:#chat-mensagens"')
        self.assertContains(resposta, f'value="{ultimo}"')
        self.assertContains(resposta, "Novo Super Chat", count=2)
        self.assertNotContains(resposta, "Mensagem anterior")

        dono = Client()
        dono.force_login(self.dono)
        dono.post(reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk]))
        resposta = self.client.get(
            self.feed, {"apos": ultimo}, headers={"HX-Request": "true"}
        )
        self.assertContains(resposta, "A transmissão foi encerrada")
        self.assertNotContains(resposta, "Novo Super Chat")
        self.assertContains(self.client.get(self.sala), "Novo Super Chat", count=1)

    def test_htmx_informa_sessao_expirada(self):
        resposta = Client().get(self.feed, headers={"HX-Request": "true"})
        self.assertContains(resposta, "Sua sessão expirou")
