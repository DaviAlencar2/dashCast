from datetime import timedelta
from unittest.mock import patch

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase
from django.utils import timezone

from apps.chat.models import Assinatura, Mensagem
from apps.contas.models import Usuario
from apps.transmissoes.models import (
    Aviso,
    Canal,
    Moderacao,
    Presenca,
    Seguimento,
    Transmissao,
)


class DemonstracaoTests(TestCase):
    def test_prepara_contas_dos_tres_papeis_e_pode_ser_repetido(self):
        call_command("preparar_demo", verbosity=0)
        dono = Usuario.objects.get(username="demo_streamer")
        moderador = Usuario.objects.get(username="demo_moderador")
        espectador = Usuario.objects.get(username="demo_espectador")
        assinante = Usuario.objects.get(username="demo_assinante")
        self.assertTrue(dono.check_password("Dashcast123!"))
        canal = Canal.objects.get(dono=dono)
        self.assertTrue(
            Moderacao.objects.filter(usuario=moderador, canal=canal).exists()
        )
        self.assertTrue(
            Seguimento.objects.filter(usuario=espectador, canal=canal).exists()
        )
        self.assertTrue(
            Assinatura.objects.filter(
                usuario=assinante, canal=canal, status="ativa"
            ).exists()
        )
        dono.set_password("Senha pessoal de demonstração")
        dono.save(update_fields=["password"])
        quantidades = {
            modelo: modelo.objects.count()
            for modelo in [
                Usuario,
                Canal,
                Moderacao,
                Seguimento,
                Assinatura,
                Mensagem,
                Aviso,
            ]
        }
        self.assertGreaterEqual(
            Usuario.objects.filter(username__startswith="demo_espectador_").count(), 60
        )
        self.assertEqual(Canal.objects.count(), 6)
        self.assertGreaterEqual(Mensagem.objects.count(), 60)
        self.assertTrue(
            Transmissao.objects.filter(
                tipo="assinantes", encerrada_em__isnull=True
            ).exists()
        )
        call_command("preparar_demo", verbosity=0)
        dono.refresh_from_db()
        self.assertTrue(dono.check_password("Senha pessoal de demonstração"))
        for modelo, quantidade in quantidades.items():
            self.assertEqual(modelo.objects.count(), quantidade)
        self.assertEqual(
            Transmissao.objects.filter(encerrada_em__isnull=True).count(), 6
        )

    def test_simulacao_renova_apenas_contas_ficticias_em_lives_ativas(self):
        call_command("preparar_demo", verbosity=0)
        real = Usuario.objects.create_user(username="espectador_real")
        live = Transmissao.objects.get(canal__dono__username="demo_streamer")
        antiga = Presenca.objects.create(
            usuario=real,
            transmissao=live,
            ultima_confirmacao=timezone.now() - timedelta(minutes=1),
        )
        fechada = Transmissao.objects.exclude(pk=live.pk).first()
        fechada.encerrada_em = timezone.now()
        fechada.save()
        agora = timezone.now()
        recente = Presenca.objects.create(
            usuario=Usuario.objects.get(username="demo_espectador_60"),
            transmissao=live,
            ultima_confirmacao=agora + timedelta(minutes=1),
        )
        with patch(
            "apps.transmissoes.management.commands.simular_espectadores.time.sleep"
        ) as pausa:
            call_command("simular_espectadores", ciclos=2, verbosity=0)
        pausa.assert_called_once_with(2)
        self.assertEqual(Presenca.objects.exclude(usuario=real).count(), 62 * 5)
        self.assertFalse(Presenca.objects.filter(transmissao=fechada).exists())
        self.assertFalse(
            Presenca.objects.exclude(usuario=real)
            .filter(ultima_confirmacao__lt=agora)
            .exists()
        )
        antiga.refresh_from_db()
        self.assertLess(antiga.ultima_confirmacao, agora - timedelta(seconds=5))
        recente.refresh_from_db()
        self.assertEqual(recente.ultima_confirmacao, agora + timedelta(minutes=1))

    def test_simulacao_recusa_ciclos_invalidos_e_permite_interromper(self):
        with self.assertRaises(CommandError):
            call_command("simular_espectadores", ciclos=0)
        with patch(
            "apps.transmissoes.management.commands.simular_espectadores.time.sleep",
            side_effect=KeyboardInterrupt,
        ):
            call_command("simular_espectadores", verbosity=0)
