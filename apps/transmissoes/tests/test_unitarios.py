from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from apps.transmissoes.models import Canal, Transmissao
from apps.transmissoes.services import (
    criar_canal,
    encerrar_transmissao,
    iniciar_transmissao,
)


class TransmissaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = get_user_model().objects.create_user(
            username="dono", nome_completo="Dono"
        )
        cls.outro = get_user_model().objects.create_user(
            username="outro", nome_completo="Outro"
        )
        cls.canal = Canal.objects.create(nome="Meu canal", dono=cls.dono)

    def iniciar(self, **dados):
        return iniciar_transmissao(
            self.dono,
            self.canal,
            **({"nome": "Minha live", "modo": "normal", "tipo": "normal"} | dados),
        )

    def test_criar_canal_define_dono_e_recusa_segundo(self):
        canal = criar_canal(self.outro, nome="Outro canal")
        self.assertEqual(canal.dono, self.outro)
        with self.assertRaisesMessage(ValidationError, "já possui um canal"):
            criar_canal(self.outro, nome="Duplicado")
        self.assertEqual(Canal.objects.filter(dono=self.outro).count(), 1)

    def test_criar_canal_recusa_nome_vazio_e_anonimo(self):
        with self.assertRaises(ValidationError):
            criar_canal(self.outro, nome="")
        with self.assertRaises(PermissionDenied):
            criar_canal(AnonymousUser(), nome="Indevido")
        self.assertFalse(Canal.objects.filter(dono=self.outro).exists())

    def test_iniciar_registra_dados_e_instante(self):
        live = self.iniciar()
        self.assertEqual(live.canal, self.canal)
        self.assertEqual(live.nome, "Minha live")
        self.assertIsNotNone(live.iniciada_em)
        self.assertIsNone(live.encerrada_em)
        self.assertIsNone(live.tempo_slow_minutos)

    def test_slow_aceita_tempo_inteiro_opcional_sem_teto_de_negocio(self):
        for tempo in [None, 1, 120, 10**12]:
            with self.subTest(tempo=tempo):
                live = self.iniciar(
                    modo="slow", tipo="assinantes", tempo_slow_minutos=tempo
                )
                self.assertEqual(live.tempo_slow_minutos, tempo)
                self.assertEqual(live.modo, "slow")
                self.assertEqual(live.tipo, "assinantes")
                encerrar_transmissao(self.dono, self.canal, live.pk)

    def test_tempo_invalido_nao_cria_live(self):
        for tempo in [0, -1, 1.5, 1.0, True, "1.5"]:
            with self.subTest(tempo=tempo), self.assertRaises(ValidationError):
                self.iniciar(modo="slow", tempo_slow_minutos=tempo)
        self.assertFalse(Transmissao.objects.exists())

    def test_dados_invalidos_nao_criam_live(self):
        for dados in [{"nome": ""}, {"modo": "invalido"}, {"tipo": "invalido"}]:
            with self.subTest(dados=dados), self.assertRaises(ValidationError):
                self.iniciar(**dados)
        self.assertFalse(Transmissao.objects.exists())

    def test_inicio_exige_dono_autenticado(self):
        for usuario in [self.outro, AnonymousUser()]:
            with self.subTest(usuario=usuario), self.assertRaises(PermissionDenied):
                iniciar_transmissao(
                    usuario, self.canal, nome="Live", modo="normal", tipo="normal"
                )
        self.assertFalse(Transmissao.objects.exists())

    def test_segunda_live_ativa_e_recusada(self):
        primeira = self.iniciar()
        with self.assertRaisesMessage(
            ValidationError, "já possui uma transmissão ativa"
        ):
            self.iniciar()
        self.assertEqual(
            list(Transmissao.objects.values_list("pk", flat=True)), [primeira.pk]
        )

    def test_banco_impede_duas_lives_ativas_no_mesmo_canal(self):
        self.iniciar()
        with self.assertRaises(IntegrityError), transaction.atomic():
            Transmissao.objects.create(
                canal=self.canal, nome="Duplicada", modo="normal", tipo="normal"
            )

    def test_colisao_de_inicio_e_convertida_em_recusa(self):
        # Simula outra requisição gravando depois da verificação inicial.
        self.iniciar()
        with patch("apps.transmissoes.services.Transmissao.objects.filter") as consulta:
            consulta.return_value.exists.return_value = False
            with self.assertRaisesMessage(
                ValidationError, "já possui uma transmissão ativa"
            ):
                self.iniciar()
        self.assertEqual(Transmissao.objects.count(), 1)

    def test_canais_diferentes_podem_ter_lives_ativas(self):
        outro_canal = criar_canal(self.outro, nome="Meu canal")
        self.iniciar()
        iniciar_transmissao(
            self.outro, outro_canal, nome="Outra", modo="normal", tipo="normal"
        )
        self.assertEqual(
            Transmissao.objects.filter(encerrada_em__isnull=True).count(), 2
        )

    def test_encerramento_preserva_sessao_e_permite_nova(self):
        primeira = self.iniciar()
        encerrar_transmissao(self.dono, self.canal, primeira.pk)
        primeira.refresh_from_db()
        self.assertIsNotNone(primeira.encerrada_em)
        self.assertGreaterEqual(primeira.encerrada_em, primeira.iniciada_em)
        self.assertEqual(primeira.nome, "Minha live")
        segunda = self.iniciar()
        self.assertNotEqual(primeira.pk, segunda.pk)
        self.assertEqual(Transmissao.objects.count(), 2)

    def test_repeticao_recusa_e_preserva_primeiro_registro(self):
        primeira = self.iniciar()
        encerrar_transmissao(self.dono, self.canal, primeira.pk)
        primeira.refresh_from_db()
        encerramento = primeira.encerrada_em
        nova = self.iniciar()
        with self.assertRaisesMessage(ValidationError, "já foi encerrada"):
            encerrar_transmissao(self.dono, self.canal, primeira.pk)
        primeira.refresh_from_db()
        nova.refresh_from_db()
        self.assertEqual(primeira.encerrada_em, encerramento)
        self.assertIsNone(nova.encerrada_em)
        self.assertEqual(Transmissao.objects.count(), 2)

    def test_sem_live_ativa_informa_e_recusa(self):
        with self.assertRaisesMessage(ValidationError, "Não há transmissão ativa"):
            encerrar_transmissao(self.dono, self.canal)
        self.assertFalse(Transmissao.objects.exists())

    def test_encerramento_recusa_outro_dono_e_transmissao_de_outro_canal(self):
        live = self.iniciar()
        with self.assertRaises(PermissionDenied):
            encerrar_transmissao(self.outro, self.canal, live.pk)
        outro_canal = criar_canal(self.outro, nome="Outro")
        with self.assertRaisesMessage(ValidationError, "Não há transmissão ativa"):
            encerrar_transmissao(self.outro, outro_canal, live.pk)
        live.refresh_from_db()
        self.assertIsNone(live.encerrada_em)

    def test_banco_recusa_tempo_menor_que_um(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Transmissao.objects.create(
                canal=self.canal, nome="Inválida", tempo_slow_minutos=0
            )
