from datetime import timedelta
from unittest.mock import patch

from django.test import Client, TestCase
from django.urls import reverse
from django.utils import timezone

from apps.chat.models import Mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import Canal, Moderacao, Transmissao
from apps.transmissoes.moderacao import revogar_moderacao


class ExclusaoMensagemTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="streamer")
        cls.moderador = Usuario.objects.create_user(username="moderador")
        cls.espectador = Usuario.objects.create_user(username="espectador")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.live = Transmissao.objects.create(nome="Ao vivo", canal=cls.canal)
        Moderacao.objects.create(canal=cls.canal, usuario=cls.moderador)
        cls.mensagem = Mensagem.objects.create(
            transmissao=cls.live, autor=cls.espectador, texto="Mensagem inadequada"
        )

    def setUp(self):
        self.client.force_login(self.moderador)
        self.sala = reverse("chat:sala", args=[self.live.pk])
        self.feed = reverse("chat:feed", args=[self.live.pk])
        self.excluir = reverse("chat:excluir", args=[self.live.pk, self.mensagem.pk])

    def test_exclusao_atualiza_feed_ja_aberto_e_preserva_registro(self):
        espectador = Client()
        espectador.force_login(self.espectador)
        outra = Mensagem.objects.create(
            transmissao=self.live, autor=self.espectador, texto="Mensagem mantida"
        )
        self.assertContains(espectador.get(self.sala), self.mensagem.texto)
        self.assertContains(self.client.get(self.sala), self.excluir)

        self.assertRedirects(self.client.post(self.excluir), self.sala)
        self.mensagem.refresh_from_db()
        self.assertIsNotNone(self.mensagem.excluida_em)
        self.assertEqual(self.mensagem.texto, "Mensagem inadequada")
        self.assertEqual(self.mensagem.transmissao, self.live)

        sala = espectador.get(self.sala)
        self.assertNotContains(sala, self.mensagem.texto)
        self.assertContains(sala, outra.texto)
        dados = espectador.get(self.feed).json()
        self.assertEqual([m["id"] for m in dados["mensagens"]], [str(outra.pk)])
        incremental = espectador.get(self.feed, {"apos": outra.pk})
        self.assertEqual(incremental.json()["excluidas"], [str(self.mensagem.pk)])
        parcial = espectador.get(
            self.feed, {"apos": outra.pk}, headers={"HX-Request": "true"}
        )
        self.assertContains(parcial, 'id="chat-excluidas"')
        self.assertEqual(parcial.context["excluidas"], [self.mensagem.pk])
        self.assertNotContains(parcial, self.mensagem.texto)

        encerramento = reverse(
            "transmissoes:encerrar", args=[self.canal.pk, self.live.pk]
        )
        self.client.force_login(self.dono)
        self.client.post(encerramento)
        self.assertNotContains(espectador.get(self.sala), self.mensagem.texto)

    def test_exclusao_exige_post_csrf_e_permissao_atual_no_canal(self):
        self.assertEqual(self.client.get(self.excluir).status_code, 405)
        csrf = Client(enforce_csrf_checks=True)
        csrf.force_login(self.moderador)
        self.assertEqual(csrf.post(self.excluir).status_code, 403)
        self.client.force_login(self.espectador)
        outro_canal = Canal.objects.create(nome="Outro canal", dono=self.espectador)
        self.assertEqual(self.client.post(self.excluir).status_code, 403)

        revogar_moderacao(self.dono, self.canal, self.moderador)
        Moderacao.objects.create(canal=outro_canal, usuario=self.moderador)
        self.client.force_login(self.moderador)
        self.assertEqual(self.client.post(self.excluir).status_code, 403)
        self.mensagem.refresh_from_db()
        self.assertIsNone(self.mensagem.excluida_em)

    def test_exclusao_recusa_mensagem_de_outra_live_e_chat_encerrado(self):
        outra_live = Transmissao.objects.create(
            nome="Sessão encerrada", canal=self.canal, encerrada_em=timezone.now()
        )
        url_incorreta = reverse("chat:excluir", args=[outra_live.pk, self.mensagem.pk])
        self.client.force_login(self.dono)
        self.assertEqual(self.client.post(url_incorreta).status_code, 404)

        self.live.encerrada_em = timezone.now()
        self.live.save(update_fields=["encerrada_em"])
        resposta = self.client.post(self.excluir, follow=True)
        self.assertContains(resposta, "A transmissão foi encerrada.")
        self.mensagem.refresh_from_db()
        self.assertIsNone(self.mensagem.excluida_em)

    def test_dono_pode_excluir_e_repetir_sem_alterar_o_primeiro_horario(self):
        self.client.force_login(self.dono)
        self.assertRedirects(self.client.post(self.excluir), self.sala)
        self.mensagem.refresh_from_db()
        primeiro_horario = self.mensagem.excluida_em
        self.assertIsNotNone(primeiro_horario)

        self.assertRedirects(self.client.post(self.excluir), self.sala)
        self.mensagem.refresh_from_db()
        self.assertEqual(self.mensagem.excluida_em, primeiro_horario)

    def test_exclusao_de_super_chat_libera_a_vaga_e_mantem_a_cota(self):
        inicio = timezone.now()
        self.mensagem.destaque_inicio = inicio
        self.mensagem.save(update_fields=["destaque_inicio"])
        for segundo in (1, 2, 30):
            Mensagem.objects.create(
                transmissao=self.live,
                autor=self.dono,
                texto=f"Destaque {segundo}",
                destaque_inicio=inicio + timedelta(seconds=segundo),
            )
        espectador = Client()
        espectador.force_login(self.espectador)
        cursor = Mensagem.objects.last().pk

        agora = inicio + timedelta(seconds=5)
        with patch("django.utils.timezone.now", return_value=agora):
            self.assertRedirects(self.client.post(self.excluir), self.sala)
            parcial = espectador.get(
                self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
            )
            self.assertNotContains(parcial, self.mensagem.texto)
            self.assertContains(parcial, "Destaque 30", count=1)
            self.assertContains(
                espectador.post(self.sala, {"texto": "Outro", "tipo": "super_chat"}),
                "Você atingiu seu limite de Super Chats",
                status_code=400,
            )

        with patch(
            "django.utils.timezone.now", return_value=agora + timedelta(seconds=30)
        ):
            parcial = espectador.get(
                self.feed, {"apos": cursor}, headers={"HX-Request": "true"}
            )
            self.assertNotContains(parcial, "Destaque 30")
