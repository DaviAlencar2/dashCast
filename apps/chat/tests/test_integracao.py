from django.test import Client, TestCase
from django.urls import reverse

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
