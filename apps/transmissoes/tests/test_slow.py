from datetime import timedelta

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase
from django.utils import timezone

from apps.chat.models import Assinatura, Mensagem
from apps.chat.services import enviar_mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import Canal, Moderacao, Timeout, Transmissao
from apps.transmissoes.slow import configurar_slow


class SlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="dono")
        cls.mod = Usuario.objects.create_user(username="mod")
        cls.alvo = Usuario.objects.create_user(username="alvo")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        Moderacao.objects.create(usuario=cls.mod, canal=cls.canal)

    def setUp(self):
        self.agora = timezone.now()
        self.live = Transmissao.objects.create(
            canal=self.canal,
            nome="Live",
            modo="slow",
            tipo="normal",
            iniciada_em=self.agora,
        )

    def enviar(self, usuario=None, segundos=0):
        return enviar_mensagem(
            usuario or self.alvo,
            self.live.pk,
            "Olá",
            agora=self.agora + timedelta(seconds=segundos),
        )

    def test_intervalo_fixo_individual_com_limite_exato_e_recusa_sem_reiniciar(self):
        self.enviar()
        self.enviar(self.mod)
        self.enviar(self.dono)
        for usuario in [self.alvo, self.mod, self.dono]:
            with (
                self.subTest(usuario=usuario),
                self.assertRaisesMessage(ValidationError, "10 segundos"),
            ):
                self.enviar(usuario, segundos=9)
            self.enviar(usuario, segundos=10)
        self.assertEqual(Mensagem.objects.count(), 6)

    def test_reconfiguracao_reinicia_espera_global_e_duracao(self):
        self.enviar()
        configurar_slow(
            self.mod,
            self.live.pk,
            modo="slow",
            tempo_slow_minutos=1,
            agora=self.agora + timedelta(seconds=20),
        )
        self.live.refresh_from_db()
        self.assertTrue(self.live.slow_ativo(self.agora + timedelta(seconds=79)))
        self.assertFalse(self.live.slow_ativo(self.agora + timedelta(seconds=80)))
        for usuario in [self.alvo, self.dono]:
            with self.subTest(usuario=usuario), self.assertRaises(ValidationError):
                self.enviar(usuario, segundos=29)
            self.enviar(usuario, segundos=30)
        configurar_slow(
            self.dono,
            self.live.pk,
            modo="normal",
            agora=self.agora + timedelta(seconds=31),
        )
        self.enviar(segundos=31)
        self.enviar(segundos=32)
        configurar_slow(
            self.dono,
            self.live.pk,
            modo="slow",
            agora=self.agora + timedelta(seconds=33),
        )
        with self.assertRaises(ValidationError):
            self.enviar(segundos=42)
        self.enviar(segundos=43)

    def test_expiracao_e_duracao_grande_sem_overflow(self):
        self.live.tempo_slow_minutos = 1
        self.live.save()
        self.enviar(segundos=59)
        self.enviar(segundos=60)
        self.enviar(segundos=61)
        configurar_slow(self.dono, self.live.pk, modo="slow", tempo_slow_minutos=10**12)
        self.live.refresh_from_db()
        self.assertTrue(self.live.slow_ativo())

    def test_configuracao_recusa_permissoes_dados_e_live_encerrada(self):
        for operador in [self.alvo, AnonymousUser()]:
            with self.subTest(operador=operador), self.assertRaises(PermissionDenied):
                configurar_slow(operador, self.live.pk, modo="normal")
        for dados in [
            {"modo": "invalido"},
            {"modo": "slow", "tempo_slow_minutos": 0},
            {"modo": "slow", "tempo_slow_minutos": 1.5},
            {"modo": "slow", "tempo_slow_minutos": 10**30},
        ]:
            with self.subTest(dados=dados), self.assertRaises(ValidationError):
                configurar_slow(self.dono, self.live.pk, **dados)
        self.live.encerrada_em = self.agora
        self.live.save()
        self.assertFalse(self.live.slow_ativo())
        with self.assertRaises(ValidationError):
            configurar_slow(self.dono, self.live.pk, modo="normal")

    def test_timeout_recusa_envio_em_live_nova_e_libera_na_expiracao(self):
        Timeout.objects.create(
            usuario=self.alvo,
            canal=self.canal,
            criada_em=self.agora,
            duracao=timedelta(seconds=10),
        )
        with self.assertRaisesMessage(ValidationError, "timeout"):
            self.enviar(segundos=9)
        self.enviar(segundos=10)
        self.live.encerrada_em = self.agora + timedelta(seconds=11)
        self.live.save()
        nova = Transmissao.objects.create(
            canal=self.canal, nome="Nova", modo="normal", tipo="normal"
        )
        Timeout.objects.create(usuario=self.alvo, canal=self.canal)
        with self.assertRaises(ValidationError):
            enviar_mensagem(self.alvo, nova.pk, "Recusada")
        self.assertEqual(Mensagem.objects.count(), 1)

    def test_assinatura_nao_ignora_slow_ou_timeout(self):
        self.live.tipo = "assinantes"
        self.live.save()
        Assinatura.objects.create(usuario=self.alvo, canal=self.canal, status="ativa")
        self.enviar()
        with self.assertRaisesMessage(ValidationError, "10 segundos"):
            self.enviar(segundos=9)
        Timeout.objects.create(usuario=self.alvo, canal=self.canal)
        with self.assertRaisesMessage(ValidationError, "timeout"):
            self.enviar(segundos=10)
        self.assertEqual(Mensagem.objects.count(), 1)
