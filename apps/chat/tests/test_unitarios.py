from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase

from apps.chat.models import Assinatura, Mensagem
from apps.chat.services import enviar_mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import Canal, Transmissao
from apps.transmissoes.services import encerrar_transmissao


class EnvioDeMensagemTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="streamer")
        cls.espectador = Usuario.objects.create_user(username="espectador")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.live = Transmissao.objects.create(
            nome="Live", canal=cls.canal, modo="normal", tipo="normal"
        )

    def test_envio_registra_autor_transmissao_e_texto(self):
        mensagem = enviar_mensagem(self.espectador, self.live.pk, "  Olá!  ")
        mensagem.refresh_from_db()

        self.assertEqual(mensagem.transmissao, self.live)
        self.assertEqual(mensagem.autor, self.espectador)
        self.assertEqual(mensagem.texto, "Olá!")
        self.assertIsNotNone(mensagem.enviada_em)

    def test_recusa_envio_sem_texto_ou_sem_autenticacao(self):
        with self.assertRaises(ValidationError):
            enviar_mensagem(self.espectador, self.live.pk, "   ")
        with self.assertRaises(PermissionDenied):
            enviar_mensagem(AnonymousUser(), self.live.pk, "Olá!")
        self.assertFalse(Mensagem.objects.exists())

    def test_encerramento_preserva_conversa_e_recusa_novo_envio(self):
        mensagem = enviar_mensagem(self.espectador, self.live.pk, "Primeira")
        encerrar_transmissao(self.dono, self.canal, self.live.pk)

        with self.assertRaisesMessage(ValidationError, "A transmissão foi encerrada"):
            enviar_mensagem(self.espectador, self.live.pk, "Segunda")

        self.assertEqual(list(Mensagem.objects.all()), [mensagem])

    def test_chat_restrito_exige_assinatura_ativa_do_proprio_canal(self):
        self.live.tipo = Transmissao.Tipo.ASSINANTES
        self.live.save(update_fields=["tipo"])
        outro_canal = Canal.objects.create(
            nome="Outro", dono=Usuario.objects.create_user(username="outro")
        )
        Assinatura.objects.create(
            canal=outro_canal, usuario=self.espectador, status=Assinatura.Status.ATIVA
        )

        with self.assertRaisesMessage(ValidationError, "assinantes ativos"):
            enviar_mensagem(self.espectador, self.live.pk, "De outro canal")

        assinatura = Assinatura(canal=self.canal, usuario=self.espectador)
        for status in (Assinatura.Status.CANCELADA, Assinatura.Status.AGUARDANDO):
            with self.subTest(status=status):
                assinatura.status = status
                assinatura.save()
                with self.assertRaisesMessage(ValidationError, "assinantes ativos"):
                    enviar_mensagem(
                        self.espectador, self.live.pk, "Sem assinatura ativa"
                    )

        self.assertFalse(Mensagem.objects.exists())
        assinatura.status = Assinatura.Status.ATIVA
        assinatura.save(update_fields=["status"])
        enviar_mensagem(self.espectador, self.live.pk, "Assinante")
        self.assertEqual(Mensagem.objects.get().texto, "Assinante")
