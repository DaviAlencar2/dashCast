from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.transmissoes.models import Canal, Transmissao


class FluxoTransmissaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = get_user_model().objects.create_user(
            username="dono", nome_completo="Dono"
        )
        cls.outro = get_user_model().objects.create_user(
            username="outro", nome_completo="Outro"
        )
        cls.canal = Canal.objects.create(nome="Canal do dono", dono=cls.dono)

    def setUp(self):
        self.client.force_login(self.dono)

    def url_inicio(self, canal=None):
        return reverse("transmissoes:iniciar", args=[(canal or self.canal).pk])

    def iniciar(self, **dados):
        return self.client.post(
            self.url_inicio(),
            {"nome": "Live de hoje", "modo": "normal", "tipo": "normal"} | dados,
        )

    def test_inicio_leva_ao_canal_ou_home_sem_obrigar_criacao(self):
        self.assertRedirects(self.client.get("/"), reverse("transmissoes:canal"))
        self.client.force_login(self.outro)
        resposta = self.client.get("/")
        self.assertContains(resposta, "Seu canal, quando você quiser.")
        self.assertContains(resposta, reverse("transmissoes:criar_canal"))
        self.assertRedirects(
            self.client.get(reverse("transmissoes:canal")),
            reverse("transmissoes:inicio"),
        )
        self.assertFalse(Canal.objects.filter(dono=self.outro).exists())

    def test_criacao_de_canal_pode_ser_adiada_e_retomada(self):
        self.client.force_login(self.outro)
        resposta = self.client.get(reverse("transmissoes:criar_canal"))
        self.assertContains(resposta, "Agora não")
        self.assertContains(resposta, f'href="{reverse("transmissoes:inicio")}"')
        self.assertContains(self.client.get("/"), "Criar canal")
        self.assertFalse(Canal.objects.filter(dono=self.outro).exists())
        self.client.post(reverse("transmissoes:criar_canal"), {"nome": "Escolhi criar"})
        self.assertRedirects(self.client.get("/"), reverse("transmissoes:canal"))

    def test_home_e_sobre_sao_publicas_com_footer_atualizado(self):
        self.client.logout()
        for url in [reverse("transmissoes:inicio"), reverse("transmissoes:sobre")]:
            with self.subTest(url=url):
                resposta = self.client.get(url)
                self.assertEqual(resposta.status_code, 200)
                self.assertContains(resposta, "©")
                self.assertContains(resposta, f'href="{reverse("transmissoes:sobre")}"')
                self.assertNotContains(resposta, "Feito para conectar.")
                self.assertNotContains(resposta, "dashcast / seu próximo ao vivo")
        self.assertContains(self.client.get("/"), reverse("contas:cadastro"))
        self.assertContains(
            self.client.get(reverse("transmissoes:sobre")), "Sobre o DashCast"
        )

    def test_home_sem_canal_e_sobre_nao_aceitam_post(self):
        self.client.force_login(self.outro)
        for url in [reverse("transmissoes:inicio"), reverse("transmissoes:sobre")]:
            with self.subTest(url=url):
                self.assertEqual(self.client.post(url).status_code, 405)
        self.assertFalse(Canal.objects.filter(dono=self.outro).exists())

    def test_criar_canal_em_etapa_separada_e_ignorar_dono_enviado(self):
        self.client.force_login(self.outro)
        url = reverse("transmissoes:criar_canal")
        self.assertContains(self.client.get(url), "Criar canal")
        resposta = self.client.post(url, {"nome": "Canal novo", "dono": self.dono.pk})
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertEqual(Canal.objects.get(dono=self.outro).nome, "Canal novo")
        self.assertContains(
            self.client.get(reverse("transmissoes:canal")), "Canal novo"
        )

    def test_canal_nome_obrigatorio_e_sem_segundo_canal(self):
        url = reverse("transmissoes:criar_canal")
        resposta = self.client.get(url, follow=True)
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertContains(resposta, "Você já possui um canal.")
        resposta = self.client.post(url, {"nome": "Outro"}, follow=True)
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertContains(resposta, "Você já possui um canal.")
        self.canal.refresh_from_db()
        self.assertEqual(self.canal.nome, "Canal do dono")
        self.assertEqual(Canal.objects.filter(dono=self.dono).count(), 1)
        self.client.force_login(self.outro)
        resposta = self.client.post(url, {"nome": ""})
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(resposta.context["form"].errors)
        self.assertFalse(Canal.objects.filter(dono=self.outro).exists())

    def test_inicio_exibe_formulario_sem_criar_live_por_get(self):
        resposta = self.client.get(self.url_inicio())
        self.assertContains(resposta, "Iniciar transmissão")
        self.assertContains(resposta, "minutos")
        self.assertFalse(Transmissao.objects.exists())

    def test_inicio_configura_limites_de_super_chat_por_grupo(self):
        form = self.client.get(self.url_inicio()).context["form"]
        self.assertEqual(form["limite_super_chats_nao_assinante"].value(), 1)
        self.assertEqual(form["limite_super_chats_assinante"].value(), 2)

        resposta = self.iniciar(
            limite_super_chats_nao_assinante="0", limite_super_chats_assinante="4"
        )
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        live = Transmissao.objects.get()
        self.assertEqual(live.limite_super_chats_nao_assinante, 0)
        self.assertEqual(live.limite_super_chats_assinante, 4)

    def test_inicio_recusa_limites_negativo_e_fracionario_de_super_chat(self):
        resposta = self.iniciar(
            limite_super_chats_nao_assinante="-1", limite_super_chats_assinante="1.5"
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertIn(
            "limite_super_chats_nao_assinante", resposta.context["form"].errors
        )
        self.assertIn("limite_super_chats_assinante", resposta.context["form"].errors)
        self.assertFalse(Transmissao.objects.exists())

    def test_iniciar_e_encerrar_pelo_fluxo_da_interface(self):
        resposta = self.iniciar(
            modo="slow",
            tempo_slow_minutos="2",
            tipo="assinantes",
            canal=999,
            encerrada_em="2020-01-01",
        )
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        live = Transmissao.objects.get()
        self.assertEqual(live.canal, self.canal)
        self.assertEqual(live.tempo_slow_minutos, 2)
        self.assertEqual(live.limite_super_chats_nao_assinante, 1)
        self.assertEqual(live.limite_super_chats_assinante, 2)
        self.assertIsNone(live.encerrada_em)
        painel = self.client.get(reverse("transmissoes:canal"))
        self.assertContains(painel, "Live de hoje")
        self.assertContains(painel, "2 minutos")
        self.assertContains(painel, "Apenas para assinantes")
        url = reverse("transmissoes:encerrar", args=[self.canal.pk, live.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.assertRedirects(self.client.post(url), reverse("transmissoes:canal"))
        live.refresh_from_db()
        self.assertIsNotNone(live.encerrada_em)
        self.assertContains(self.client.get(reverse("transmissoes:canal")), "Encerrada")
        self.assertRedirects(self.iniciar(), reverse("transmissoes:canal"))
        self.assertEqual(Transmissao.objects.count(), 2)

    def test_slow_aceita_vazio_um_e_inteiro_grande(self):
        for tempo in ["", "1", "1000000000000"]:
            with self.subTest(tempo=tempo):
                self.assertEqual(
                    self.iniciar(modo="slow", tempo_slow_minutos=tempo).status_code, 302
                )
                live = Transmissao.objects.get(encerrada_em__isnull=True)
                self.assertEqual(live.tempo_slow_minutos, int(tempo) if tempo else None)
                if not tempo:
                    self.assertContains(
                        self.client.get(reverse("transmissoes:canal")),
                        "Sem tempo definido",
                    )
                self.client.post(
                    reverse("transmissoes:encerrar", args=[self.canal.pk, live.pk])
                )

    def test_campos_invalidos_nao_iniciam_transmissao(self):
        for dados in [
            {"nome": ""},
            {"modo": "outro"},
            {"tipo": "outro"},
            *[
                {"modo": "slow", "tempo_slow_minutos": valor}
                for valor in ["0", "-1", "1.5", "1,5", "1.0", "abc"]
            ],
        ]:
            with self.subTest(dados=dados):
                resposta = self.iniciar(**dados)
                self.assertEqual(resposta.status_code, 200)
                self.assertTrue(resposta.context["form"].errors)
                self.assertFalse(Transmissao.objects.exists())

    def test_duplicidade_mostra_recusa_sem_alterar_primeira_live(self):
        self.iniciar()
        resposta = self.client.post(
            self.url_inicio(),
            {"nome": "Duplicada", "modo": "normal", "tipo": "normal"},
            follow=True,
        )
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertContains(resposta, "já possui uma transmissão ativa")
        self.assertTemplateNotUsed(resposta, "transmissoes/transmissao_form.html")
        self.assertEqual(Transmissao.objects.count(), 1)
        self.assertEqual(Transmissao.objects.get().nome, "Live de hoje")

    def test_rota_de_criacao_nao_exibe_formulario_com_live_ativa(self):
        self.iniciar()
        resposta = self.client.get(self.url_inicio(), follow=True)
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertContains(resposta, "já possui uma transmissão ativa")
        self.assertTemplateNotUsed(resposta, "transmissoes/transmissao_form.html")
        self.assertEqual(Transmissao.objects.count(), 1)

    def test_post_invalido_tambem_e_bloqueado_com_live_ativa(self):
        self.iniciar()
        resposta = self.client.post(self.url_inicio(), {}, follow=True)
        self.assertRedirects(resposta, reverse("transmissoes:canal"))
        self.assertContains(resposta, "já possui uma transmissão ativa")
        self.assertTemplateNotUsed(resposta, "transmissoes/transmissao_form.html")
        self.assertEqual(Transmissao.objects.count(), 1)

    def test_live_de_outro_canal_nao_bloqueia_formulario(self):
        self.iniciar()
        outro_canal = Canal.objects.create(nome="Outro canal", dono=self.outro)
        self.client.force_login(self.outro)
        resposta = self.client.get(self.url_inicio(outro_canal))
        self.assertEqual(resposta.status_code, 200)
        self.assertTemplateUsed(resposta, "transmissoes/transmissao_form.html")

    def test_outro_usuario_nao_pode_iniciar_ou_encerrar(self):
        self.iniciar()
        live = Transmissao.objects.get()
        self.client.force_login(self.outro)
        for url in [
            self.url_inicio(),
            reverse("transmissoes:encerrar", args=[self.canal.pk, live.pk]),
        ]:
            with self.subTest(url=url):
                resposta = self.client.post(
                    url, {"nome": "Indevida", "modo": "normal", "tipo": "normal"}
                )
                self.assertEqual(resposta.status_code, 403)
                self.assertContains(resposta, "permissão", status_code=403)
        live.refresh_from_db()
        self.assertIsNone(live.encerrada_em)
        self.assertEqual(Transmissao.objects.count(), 1)

    def test_repeticao_e_ausencia_de_live_mostram_recusa(self):
        ausente = reverse("transmissoes:encerrar", args=[self.canal.pk, 999])
        self.assertContains(
            self.client.post(ausente), "Não há transmissão ativa", status_code=409
        )
        self.iniciar()
        live = Transmissao.objects.get()
        url = reverse("transmissoes:encerrar", args=[self.canal.pk, live.pk])
        self.client.post(url)
        live.refresh_from_db()
        primeiro_instante = live.encerrada_em
        self.iniciar(nome="Nova")
        self.assertContains(self.client.post(url), "já foi encerrada", status_code=409)
        live.refresh_from_db()
        self.assertEqual(live.encerrada_em, primeiro_instante)
        self.assertEqual(
            Transmissao.objects.filter(encerrada_em__isnull=True).count(), 1
        )

    def test_visitantes_nao_podem_acessar_ou_alterar(self):
        self.client.logout()
        for url in [
            reverse("transmissoes:canal"),
            reverse("transmissoes:criar_canal"),
            self.url_inicio(),
            reverse("transmissoes:encerrar", args=[self.canal.pk, 999]),
        ]:
            for metodo in [self.client.get, self.client.post]:
                with self.subTest(url=url, metodo=metodo.__name__):
                    resposta = metodo(url)
                    self.assertEqual(resposta.status_code, 302)
                    self.assertTrue(resposta.url.startswith(reverse("contas:login")))
        self.assertFalse(Transmissao.objects.exists())

    def test_mutacoes_exigem_csrf(self):
        cliente = Client(enforce_csrf_checks=True)
        cliente.force_login(self.dono)
        for url in [
            reverse("transmissoes:criar_canal"),
            self.url_inicio(),
            reverse("transmissoes:encerrar", args=[self.canal.pk, 999]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(cliente.post(url, {}).status_code, 403)
        self.assertFalse(Transmissao.objects.exists())

    def test_canal_inexistente_retorna_404(self):
        self.assertEqual(
            self.client.get(reverse("transmissoes:iniciar", args=[999])).status_code,
            404,
        )
