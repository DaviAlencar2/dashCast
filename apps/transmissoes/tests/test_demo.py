from django.core.management import call_command
from django.test import TestCase

from apps.chat.models import Assinatura
from apps.contas.models import Usuario
from apps.transmissoes.models import Aviso, Canal, Moderacao, Seguimento, Transmissao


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
        call_command("preparar_demo", verbosity=0)
        self.assertEqual(Usuario.objects.count(), 4)
        self.assertEqual(Canal.objects.count(), 1)
        self.assertEqual(
            Transmissao.objects.filter(encerrada_em__isnull=True).count(), 1
        )
        self.assertEqual(Aviso.objects.count(), 1)
