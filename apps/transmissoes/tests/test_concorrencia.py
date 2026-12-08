from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier, Event
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import (
    NotSupportedError,
    close_old_connections,
    connection,
    connections,
    transaction,
)
from django.db.transaction import TransactionManagementError
from django.test import TransactionTestCase
from django.utils import timezone

from apps.chat.models import Mensagem
from apps.chat.services import enviar_mensagem
from apps.contas.models import Usuario
from apps.transmissoes.avisos import eventos
from apps.transmissoes.locks import bloquear_usuarios
from apps.transmissoes.models import (
    Aviso,
    Canal,
    ChaveConcorrencia,
    Moderacao,
    Presenca,
    Seguimento,
    Timeout,
    Transmissao,
)
from apps.transmissoes.moderacao import (
    aplicar_timeout,
    conceder_moderacao,
    remover_timeout,
)
from apps.transmissoes.slow import configurar_slow


class ConcorrenciaTests(TransactionTestCase):
    def setUp(self):
        self.dono = Usuario.objects.create_user(username="dono")
        self.alvo = Usuario.objects.create_user(username="alvo")
        self.canal = Canal.objects.create(nome="Canal", dono=self.dono)
        self.live = Transmissao.objects.create(
            canal=self.canal, nome="Live", modo="normal", tipo="normal"
        )
        self.agora = timezone.now()
        Presenca.objects.create(
            usuario=self.alvo, transmissao=self.live, ultima_confirmacao=self.agora
        )
        Seguimento.objects.create(usuario=self.alvo, canal=self.canal)

    def executar(self, operacao):
        close_old_connections()
        try:
            operacao()
            return "permitida"
        except ValidationError:
            return "recusada"
        finally:
            connections.close_all()

    def disputar(self, primeira, segunda):
        barreira = Barrier(2)

        def executar(operacao):
            barreira.wait(timeout=5)
            return self.executar(operacao)

        with ThreadPoolExecutor(max_workers=2) as pool:
            resultados = [pool.submit(executar, op) for op in [primeira, segunda]]
            return [futuro.result(timeout=10) for futuro in resultados]

    def aplicar(self):
        return aplicar_timeout(self.dono, self.live.pk, self.alvo, agora=self.agora)

    def test_duas_primeiras_aplicacoes_criam_uma_so_punicao(self):
        self.assertCountEqual(
            self.disputar(self.aplicar, self.aplicar), ["permitida", "recusada"]
        )
        self.assertEqual(Timeout.objects.count(), 1)
        self.assertEqual(Aviso.objects.count(), 1)

    def test_duas_remocoes_preservam_primeiro_instante(self):
        puni = self.aplicar()
        op = lambda: remover_timeout(
            self.dono, puni.pk, agora=self.agora + timedelta(seconds=1)
        )
        self.assertCountEqual(self.disputar(op, op), ["permitida", "recusada"])
        puni.refresh_from_db()
        self.assertEqual(puni.duracao, timedelta(seconds=1))

    def test_timeout_contra_concessao_nao_produz_moderador_punido(self):
        resultado = self.disputar(
            self.aplicar, lambda: conceder_moderacao(self.dono, self.canal, self.alvo)
        )
        self.assertCountEqual(resultado, ["permitida", "recusada"])
        self.assertNotEqual(Timeout.objects.exists(), Moderacao.objects.exists())

    def test_envios_simultaneos_nao_contornam_slow(self):
        self.live.modo = "slow"
        self.live.save()
        op = lambda: enviar_mensagem(
            self.alvo, self.live.pk, "Concorrente", agora=self.agora
        )
        self.assertCountEqual(self.disputar(op, op), ["permitida", "recusada"])
        self.assertEqual(Mensagem.objects.count(), 1)

    def test_envio_aguarda_timeout_em_confirmacao_e_depois_recusa(self):
        salvo = Event()
        liberar = Event()
        iniciou_envio = Event()
        terminou_envio = Event()

        def aplicar_sem_confirmar():
            with transaction.atomic():
                self.aplicar()
                salvo.set()
                if not liberar.wait(timeout=5):
                    raise RuntimeError("Teste não liberou a transação")

        def enviar():
            iniciou_envio.set()
            try:
                enviar_mensagem(self.alvo, self.live.pk, "Recusada")
            finally:
                terminou_envio.set()

        with ThreadPoolExecutor(max_workers=2) as pool:
            primeiro = pool.submit(self.executar, aplicar_sem_confirmar)
            self.assertTrue(salvo.wait(timeout=5))
            segundo = pool.submit(self.executar, enviar)
            try:
                self.assertTrue(iniciou_envio.wait(timeout=5))
                self.assertFalse(terminou_envio.wait(timeout=0.15))
            finally:
                liberar.set()
            self.assertEqual(primeiro.result(timeout=10), "permitida")
            self.assertEqual(segundo.result(timeout=10), "recusada")
        self.assertFalse(Mensagem.objects.exists())

    def test_reconfiguracao_contra_envio_preserva_nova_espera(self):
        op = lambda: configurar_slow(
            self.dono, self.live.pk, modo="slow", agora=self.agora
        )
        enviar = lambda: enviar_mensagem(
            self.alvo, self.live.pk, "Antes ou recusada", agora=self.agora
        )
        resultado = self.disputar(op, enviar)
        self.assertEqual(resultado[0], "permitida")
        self.assertIn(resultado[1], ["permitida", "recusada"])
        with self.assertRaises(ValidationError):
            enviar_mensagem(
                self.alvo,
                self.live.pk,
                "Depois",
                agora=self.agora + timedelta(seconds=9),
            )

    def test_envio_aguarda_remocao_em_confirmacao_e_depois_permite(self):
        puni = self.aplicar()
        salvo = Event()
        liberar = Event()
        iniciou_envio = Event()
        terminou_envio = Event()

        def remover_sem_confirmar():
            with transaction.atomic():
                remover_timeout(self.dono, puni.pk)
                salvo.set()
                if not liberar.wait(timeout=5):
                    raise RuntimeError("Teste não confirmou remoção")

        def enviar():
            iniciou_envio.set()
            try:
                enviar_mensagem(self.alvo, self.live.pk, "Depois da remoção")
            finally:
                terminou_envio.set()

        with ThreadPoolExecutor(max_workers=2) as pool:
            primeiro = pool.submit(self.executar, remover_sem_confirmar)
            self.assertTrue(salvo.wait(timeout=5))
            segundo = pool.submit(self.executar, enviar)
            try:
                self.assertTrue(iniciou_envio.wait(timeout=5))
                self.assertFalse(terminou_envio.wait(timeout=0.15))
            finally:
                liberar.set()
            self.assertEqual(primeiro.result(timeout=10), "permitida")
            self.assertEqual(segundo.result(timeout=10), "permitida")
        self.assertEqual(Mensagem.objects.get().texto, "Depois da remoção")

    def test_outro_canal_e_ids_de_64_bits_nao_compartilham_lock(self):
        travou = Event()
        liberar = Event()

        def segurar():
            with transaction.atomic():
                bloquear_usuarios(2**40, [2**48])
                travou.set()
                if not liberar.wait(timeout=5):
                    raise RuntimeError("Teste não liberou o lock")

        with ThreadPoolExecutor(max_workers=1) as pool:
            futuro = pool.submit(self.executar, segurar)
            self.assertTrue(travou.wait(timeout=5))
            try:
                with transaction.atomic():
                    with connection.cursor() as cursor:
                        cursor.execute("SET LOCAL lock_timeout = '1s'")
                    bloquear_usuarios(2**40 + 2**32, [2**48])
            finally:
                liberar.set()
            self.assertEqual(futuro.result(timeout=10), "permitida")
        self.assertEqual(ChaveConcorrencia.objects.count(), 2)

    def test_locks_exigem_postgres_e_transacao(self):
        with self.assertRaises(TransactionManagementError):
            bloquear_usuarios(self.canal.pk, [self.alvo.pk])
        with (
            patch.object(connection, "vendor", "sqlite"),
            self.assertRaises(NotSupportedError),
        ):
            bloquear_usuarios(self.canal.pk, [self.alvo.pk])

    def test_sse_nao_le_antes_do_commit_e_nao_perde_id_menor_confirmado_depois(self):
        salvo = Event()
        liberar = Event()

        def gravar():
            with transaction.atomic():
                Aviso.objects.create(usuario=self.alvo, texto="Confirmado depois")
                salvo.set()
                if not liberar.wait(timeout=5):
                    raise RuntimeError("Teste não confirmou aviso")

        with ThreadPoolExecutor(max_workers=1) as pool:
            futuro = pool.submit(self.executar, gravar)
            self.assertTrue(salvo.wait(timeout=5))
            Aviso.objects.create(usuario=self.alvo, texto="Confirmado antes")
            stream = eventos(self.alvo.pk)
            try:
                self.assertIn("Confirmado antes", next(stream))
                liberar.set()
                self.assertEqual(futuro.result(timeout=10), "permitida")
                with patch("apps.transmissoes.avisos.time.sleep"):
                    self.assertIn("Confirmado depois", next(stream))
            finally:
                liberar.set()
                stream.close()
