from datetime import timedelta

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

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
from apps.transmissoes.moderacao import (
    aplicar_timeout,
    conceder_moderacao,
    confirmar_presenca,
    pode_moderar,
    remover_timeout,
    revogar_moderacao,
    seguir_canal,
    timeout_ativo,
)


class ModeracaoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.dono = Usuario.objects.create_user(username="dono")
        cls.mod = Usuario.objects.create_user(username="mod")
        cls.alvo = Usuario.objects.create_user(username="alvo")
        cls.outro = Usuario.objects.create_user(username="outro")
        cls.canal = Canal.objects.create(nome="Canal", dono=cls.dono)
        cls.outro_canal = Canal.objects.create(nome="Outro", dono=cls.outro)
        cls.live = Transmissao.objects.create(
            canal=cls.canal, nome="Live", modo="normal", tipo="normal"
        )

    def setUp(self):
        self.agora = timezone.now()

    def preparar_mod(self):
        return Moderacao.objects.create(usuario=self.mod, canal=self.canal)

    def participar(self):
        return confirmar_presenca(self.alvo, self.live, agora=self.agora)

    def test_vinculos_e_presenca_sao_unicos_por_par(self):
        for model, dados in [
            (Seguimento, {"usuario": self.alvo, "canal": self.canal}),
            (Moderacao, {"usuario": self.mod, "canal": self.canal}),
            (Presenca, {"usuario": self.alvo, "transmissao": self.live}),
        ]:
            with self.subTest(model=model):
                model.objects.create(**dados)
                with self.assertRaises(IntegrityError), transaction.atomic():
                    model.objects.create(**dados)

    def test_conceder_e_revogar_sem_live_e_sem_assinatura(self):
        self.live.encerrada_em = self.agora
        self.live.save()
        seguir_canal(self.alvo, self.canal)
        vinculo = conceder_moderacao(self.dono, self.canal, self.alvo, agora=self.agora)
        self.assertEqual(vinculo.concedida_em, self.agora)
        self.assertTrue(pode_moderar(self.alvo, self.canal))
        self.assertTrue(pode_moderar(self.dono, self.canal))
        self.assertFalse(pode_moderar(self.alvo, self.outro_canal))
        self.assertFalse(pode_moderar(AnonymousUser(), self.canal))
        revogar_moderacao(self.dono, self.canal, self.alvo)
        self.assertFalse(Moderacao.objects.filter(pk=vinculo.pk).exists())
        self.assertFalse(pode_moderar(self.alvo, self.canal))
        self.assertEqual(Aviso.objects.filter(usuario=self.alvo).count(), 2)

    def test_recusas_da_concessao_preservam_vinculos(self):
        with self.assertRaises(ValidationError):
            conceder_moderacao(self.dono, self.canal, self.alvo)
        seguir_canal(self.alvo, self.canal)
        for operador in [self.outro, self.mod, AnonymousUser()]:
            with self.subTest(operador=operador), self.assertRaises(PermissionDenied):
                conceder_moderacao(operador, self.canal, self.alvo)
        with self.assertRaises(ValidationError):
            conceder_moderacao(self.dono, self.canal, self.dono)
        Timeout.objects.create(usuario=self.alvo, canal=self.canal)
        with self.assertRaisesMessage(ValidationError, "timeout"):
            conceder_moderacao(self.dono, self.canal, self.alvo)
        self.assertFalse(Moderacao.objects.exists())
        self.assertFalse(Aviso.objects.exists())

    def test_repeticoes_e_revogacao_sem_permissao_sao_recusadas(self):
        seguir_canal(self.mod, self.canal)
        conceder_moderacao(self.dono, self.canal, self.mod)
        with self.assertRaises(ValidationError):
            conceder_moderacao(self.dono, self.canal, self.mod)
        with self.assertRaises(ValidationError):
            revogar_moderacao(self.dono, self.canal, self.alvo)
        with self.assertRaises(PermissionDenied):
            revogar_moderacao(self.outro, self.canal, self.mod)
        self.assertTrue(pode_moderar(self.mod, self.canal))

    def test_presenca_renova_sem_duplicar_nem_regredir_horario(self):
        presenca = self.participar()
        confirmar_presenca(
            self.alvo, self.live, agora=self.agora + timedelta(seconds=2)
        )
        confirmar_presenca(self.alvo, self.live, agora=self.agora)
        presenca.refresh_from_db()
        self.assertEqual(Presenca.objects.count(), 1)
        self.assertEqual(presenca.ultima_confirmacao, self.agora + timedelta(seconds=2))
        with self.assertRaises(PermissionDenied):
            confirmar_presenca(AnonymousUser(), self.live)
        self.live.encerrada_em = self.agora
        self.live.save()
        self.assertIsNone(confirmar_presenca(self.alvo, self.live))

    def test_timeout_expira_inclusive_na_igualdade_e_tem_escopo_de_canal(self):
        puni = Timeout.objects.create(
            usuario=self.alvo,
            canal=self.canal,
            criada_em=self.agora,
            duracao=timedelta(minutes=1),
        )
        self.assertTrue(puni.ativo)
        self.assertTrue(
            timeout_ativo(self.alvo, self.canal, self.agora + timedelta(seconds=59))
        )
        self.assertFalse(
            timeout_ativo(self.alvo, self.canal, self.agora + timedelta(minutes=1))
        )
        self.assertFalse(timeout_ativo(self.alvo, self.outro_canal, self.agora))
        self.assertFalse(puni.esta_ativo(self.agora + timedelta(minutes=2)))

    def test_aplicar_por_moderador_e_remover_por_outro_preserva_historico(self):
        self.preparar_mod()
        self.participar()
        puni = aplicar_timeout(
            self.mod, self.live.pk, self.alvo, minutos=None, agora=self.agora
        )
        self.assertIsNone(puni.duracao)
        self.assertTrue(puni.esta_ativo(self.agora + timedelta(days=100)))
        self.live.encerrada_em = self.agora
        self.live.save()
        remover_timeout(
            self.dono,
            puni.pk,
            agora=self.agora + timedelta(seconds=2, microseconds=123),
        )
        puni.refresh_from_db()
        self.assertEqual(puni.duracao, timedelta(seconds=2, microseconds=123))
        self.assertFalse(puni.esta_ativo(self.agora + puni.duracao))
        self.assertEqual(Timeout.objects.count(), 1)
        with self.assertRaises(ValidationError):
            remover_timeout(self.mod, puni.pk, agora=self.agora + timedelta(seconds=3))

    def test_aplicar_exige_live_presenca_e_alvo_nao_protegido(self):
        self.preparar_mod()
        with self.assertRaisesMessage(ValidationError, "participando"):
            aplicar_timeout(self.dono, self.live.pk, self.alvo, agora=self.agora)
        self.participar()
        with self.assertRaisesMessage(ValidationError, "participando"):
            aplicar_timeout(
                self.dono,
                self.live.pk,
                self.alvo,
                agora=self.agora + timedelta(seconds=6),
            )
        for alvo in [self.dono, self.mod]:
            with self.subTest(alvo=alvo), self.assertRaises(ValidationError):
                aplicar_timeout(self.mod, self.live.pk, alvo, agora=self.agora)
        with self.assertRaises(PermissionDenied):
            aplicar_timeout(self.outro, self.live.pk, self.alvo)
        Moderacao.objects.create(usuario=self.outro, canal=self.canal)
        with self.assertRaises(ValidationError):
            aplicar_timeout(self.mod, self.live.pk, self.outro, agora=self.agora)
        self.live.encerrada_em = self.agora
        self.live.save()
        with self.assertRaisesMessage(ValidationError, "encerrada"):
            aplicar_timeout(self.dono, self.live.pk, self.alvo)
        self.assertFalse(Timeout.objects.exists())

    def test_reaplicacao_e_duracoes_invalidas_nao_gravam(self):
        self.participar()
        for minutos in [1.5, True, "2", 10**30]:
            with self.subTest(minutos=minutos), self.assertRaises(ValidationError):
                aplicar_timeout(self.dono, self.live.pk, self.alvo, minutos=minutos)
        puni = aplicar_timeout(
            self.dono, self.live.pk, self.alvo, minutos=1, agora=self.agora
        )
        with self.assertRaisesMessage(ValidationError, "ativo"):
            aplicar_timeout(self.dono, self.live.pk, self.alvo, agora=self.agora)
        with self.assertRaises(PermissionDenied):
            remover_timeout(self.outro, puni.pk)
        with self.assertRaises(ValidationError):
            remover_timeout(self.dono, puni.pk, agora=self.agora + timedelta(minutes=1))
        confirmar_presenca(
            self.alvo, self.live, agora=self.agora + timedelta(minutes=1)
        )
        aplicar_timeout(
            self.dono, self.live.pk, self.alvo, agora=self.agora + timedelta(minutes=1)
        )
        self.assertEqual(Timeout.objects.count(), 2)

    def test_rollback_nao_deixa_punicao_ou_aviso(self):
        self.participar()
        with self.assertRaises(RuntimeError), transaction.atomic():
            aplicar_timeout(self.dono, self.live.pk, self.alvo, agora=self.agora)
            raise RuntimeError("desfazer")
        self.assertFalse(Timeout.objects.exists())
        self.assertFalse(Aviso.objects.exists())

    def test_timeout_longo_nao_soma_duracao_ao_timestamp(self):
        self.participar()
        puni = aplicar_timeout(
            self.dono, self.live.pk, self.alvo, minutos=10**12, agora=self.agora
        )
        puni.refresh_from_db()
        self.assertEqual(puni.duracao, timedelta(minutes=10**12))
        self.assertTrue(puni.esta_ativo(self.agora + timedelta(days=1)))
        self.assertTrue(timeout_ativo(self.alvo, self.canal, self.agora))

    def test_anonimo_nao_segue_aplica_ou_remove_timeout(self):
        with self.assertRaises(PermissionDenied):
            seguir_canal(AnonymousUser(), self.canal)
        with self.assertRaises(PermissionDenied):
            aplicar_timeout(AnonymousUser(), self.live.pk, self.alvo)
        with self.assertRaises(PermissionDenied):
            remover_timeout(AnonymousUser(), 999999)

    def test_modera_varios_canais_e_revogacao_nao_afeta_o_outro(self):
        for operador, canal in [
            (self.dono, self.canal),
            (self.outro, self.outro_canal),
        ]:
            seguir_canal(self.alvo, canal)
            conceder_moderacao(operador, canal, self.alvo)
        revogar_moderacao(self.dono, self.canal, self.alvo)
        self.assertFalse(pode_moderar(self.alvo, self.canal))
        self.assertTrue(pode_moderar(self.alvo, self.outro_canal))
