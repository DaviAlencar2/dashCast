from django.test import Client, TestCase
from django.urls import reverse

from apps.chat.models import Mensagem
from apps.contas.models import Usuario
from apps.reportes.models import Reporte
from apps.transmissoes.models import Canal, Moderacao, Transmissao


class ReporteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="streamer")
        cls.moderador = Usuario.objects.create_user(username="moderador")
        cls.espectador = Usuario.objects.create_user(username="espectador")
        cls.autor = Usuario.objects.create_user(username="autor")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.live = Transmissao.objects.create(
            canal=cls.canal, nome="Live", modo="normal", tipo="assinantes"
        )
        cls.mensagem = Mensagem.objects.create(
            transmissao=cls.live, autor=cls.autor, texto="Mensagem reportada"
        )
        Moderacao.objects.create(usuario=cls.moderador, canal=cls.canal)

    def setUp(self):
        self.client.force_login(self.espectador)
        self.sala = reverse("chat:sala", args=[self.live.pk])
        self.criar = reverse("reportes:criar", args=[self.live.pk, self.mensagem.pk])
        self.lista = reverse("reportes:lista", args=[self.live.pk])

    def test_leitor_do_chat_restrito_reporta_mensagem_visivel(self):
        sala = self.client.get(self.sala)
        self.assertContains(sala, f'action="{self.criar}"')
        self.assertNotContains(sala, f'href="{self.lista}"')
        resposta = self.client.post(self.criar, {"usuario": self.dono.pk}, follow=True)
        self.assertRedirects(resposta, self.sala)
        self.assertContains(resposta, "Reporte enviado.")
        reporte = Reporte.objects.get()
        self.assertEqual(reporte.usuario, self.espectador)
        self.assertEqual(reporte.mensagem, self.mensagem)
        self.assertTrue(Mensagem.objects.filter(pk=self.mensagem.pk).exists())

    def test_repeticao_do_mesmo_reporte_nao_duplica_registro(self):
        self.assertRedirects(self.client.post(self.criar), self.sala)
        resposta = self.client.post(self.criar, follow=True)
        self.assertContains(resposta, "Você já reportou esta mensagem.")
        self.assertEqual(Reporte.objects.count(), 1)
        self.client.force_login(self.moderador)
        self.assertRedirects(self.client.post(self.criar), self.sala)
        self.assertEqual(Reporte.objects.count(), 2)

    def test_dono_e_moderador_identificam_mensagem_da_transmissao(self):
        self.client.post(self.criar)
        anterior = Transmissao.objects.create(
            canal=self.canal,
            nome="Outra sessão",
            modo="normal",
            tipo="normal",
            encerrada_em=self.mensagem.enviada_em,
        )
        reporte_anterior = Mensagem.objects.create(
            transmissao=anterior, autor=self.autor, texto="Conteúdo de outra sessão"
        )
        Reporte.objects.create(usuario=self.espectador, mensagem=reporte_anterior)

        for usuario in (self.dono, self.moderador):
            with self.subTest(usuario=usuario.username):
                self.client.force_login(usuario)
                self.assertContains(self.client.get(self.sala), self.lista)
                resposta = self.client.get(self.lista)
                self.assertContains(resposta, self.mensagem.texto)
                self.assertContains(resposta, self.mensagem.autor.username)
                self.assertContains(
                    resposta, f"{self.sala}#mensagem-{self.mensagem.pk}"
                )
                self.assertNotContains(resposta, reporte_anterior.texto)

    def test_lista_sinaliza_reporte_excluido_e_preserva_link_da_mensagem_visivel(self):
        visivel = Mensagem.objects.create(
            transmissao=self.live, autor=self.autor, texto="Outra mensagem reportada"
        )
        self.assertRedirects(self.client.post(self.criar), self.sala)
        criar_visivel = reverse("reportes:criar", args=[self.live.pk, visivel.pk])
        self.assertRedirects(self.client.post(criar_visivel), self.sala)

        self.client.force_login(self.moderador)
        excluir = reverse("chat:excluir", args=[self.live.pk, self.mensagem.pk])
        self.assertRedirects(self.client.post(excluir), self.sala)

        resposta = self.client.get(self.lista)
        self.assertNotContains(
            resposta, f'href="{self.sala}#mensagem-{self.mensagem.pk}"'
        )
        self.assertContains(resposta, "Mensagem excluída", count=1)
        self.assertContains(resposta, self.mensagem.texto)
        self.assertContains(
            resposta, f"Reportada por {self.espectador.username}", count=2
        )
        self.assertContains(resposta, f'href="{self.sala}#mensagem-{visivel.pk}"')
        self.assertEqual(Reporte.objects.filter(mensagem=self.mensagem).count(), 1)

    def test_consulta_respeita_o_canal_e_a_revogacao(self):
        feed = reverse("chat:feed", args=[self.live.pk])
        self.assertEqual(self.client.get(self.lista).status_code, 403)
        self.assertIsNone(self.client.get(feed).json()["moderacao_html"])
        outro_dono = Usuario.objects.create_user(username="outro_dono")
        outro_canal = Canal.objects.create(dono=outro_dono, nome="Outro canal")
        outra_live = Transmissao.objects.create(
            canal=outro_canal, nome="Outra", modo="normal", tipo="normal"
        )
        self.client.force_login(self.moderador)
        self.assertEqual(
            self.client.get(
                reverse("reportes:lista", args=[outra_live.pk])
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get(self.lista).status_code, 200)
        self.assertIn(
            f'href="{self.lista}"', self.client.get(feed).json()["moderacao_html"]
        )
        dono = Client()
        dono.force_login(self.dono)
        dono.post(
            reverse("transmissoes:revogar", args=[self.canal.pk, self.moderador.pk])
        )
        self.assertEqual(self.client.get(self.lista).status_code, 403)
        self.assertIsNone(self.client.get(feed).json()["moderacao_html"])

    def test_post_valida_sessao_csrf_e_transmissao_da_mensagem(self):
        anonimo = Client()
        self.assertEqual(anonimo.post(self.criar).status_code, 302)
        self.assertEqual(self.client.get(self.criar).status_code, 405)
        protegido = Client(enforce_csrf_checks=True)
        protegido.force_login(self.espectador)
        self.assertEqual(protegido.post(self.criar).status_code, 403)
        anterior = Transmissao.objects.create(
            canal=self.canal,
            nome="Histórico",
            modo="normal",
            tipo="normal",
            encerrada_em=self.mensagem.enviada_em,
        )
        url = reverse("reportes:criar", args=[anterior.pk, self.mensagem.pk])
        self.assertEqual(self.client.post(url).status_code, 404)
        self.assertFalse(Reporte.objects.exists())

    def test_feed_expoe_acao_para_mensagem_nova(self):
        resposta = self.client.get(reverse("chat:feed", args=[self.live.pk]))
        self.assertEqual(resposta.json()["mensagens"][0]["reporte_url"], self.criar)

    def test_atualizacao_htmx_inclui_reporte_para_mensagem_nova(self):
        feed = reverse("chat:feed", args=[self.live.pk])
        resposta = self.client.get(feed, headers={"HX-Request": "true"})
        self.assertContains(resposta, 'hx-swap-oob="beforeend:#chat-mensagens"')
        self.assertContains(resposta, f'id="mensagem-{self.mensagem.pk}"')
        self.assertContains(resposta, f'action="{self.criar}"')

    def test_historico_permite_reportar_e_consultar_a_mensagem(self):
        dono = Client()
        dono.force_login(self.dono)
        dono.post(reverse("transmissoes:encerrar", args=[self.canal.pk, self.live.pk]))

        self.assertContains(self.client.get(self.sala), self.criar)
        self.assertRedirects(self.client.post(self.criar), self.sala)
        self.assertContains(dono.get(self.lista), self.mensagem.texto)
