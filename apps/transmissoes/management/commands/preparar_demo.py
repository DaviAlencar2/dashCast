from django.core.management.base import BaseCommand
from django.db import transaction

from apps.chat.models import Assinatura
from apps.contas.models import Usuario
from apps.transmissoes.models import Canal, Moderacao, Transmissao
from apps.transmissoes.moderacao import conceder_moderacao, seguir_canal
from apps.transmissoes.services import iniciar_transmissao


class Command(BaseCommand):
    help = "Prepara contas e uma live de demonstração sem duplicar registros."

    @transaction.atomic
    def handle(self, *args, **options):
        usuarios = {}
        for papel in ["streamer", "moderador", "espectador", "assinante"]:
            usuario, criado = Usuario.objects.get_or_create(
                username=f"demo_{papel}", defaults={"nome_completo": f"Demo {papel}"}
            )
            if criado:
                usuario.set_password("Dashcast123!")
                usuario.save(update_fields=["password"])
            usuarios[papel] = usuario
        dono = usuarios["streamer"]
        canal, _ = Canal.objects.get_or_create(
            dono=dono, defaults={"nome": "Canal de demonstração"}
        )
        for papel in ["moderador", "espectador", "assinante"]:
            seguir_canal(usuarios[papel], canal)
        if not Moderacao.objects.filter(
            usuario=usuarios["moderador"], canal=canal
        ).exists():
            conceder_moderacao(dono, canal, usuarios["moderador"])
        Assinatura.objects.get_or_create(
            usuario=usuarios["assinante"],
            canal=canal,
            defaults={"status": Assinatura.Status.ATIVA},
        )
        if not Transmissao.objects.filter(
            canal=canal, encerrada_em__isnull=True
        ).exists():
            iniciar_transmissao(
                dono, canal, nome="Live de demonstração", modo="normal", tipo="normal"
            )
        self.stdout.write(
            self.style.SUCCESS(
                "Contas demo_* e live disponíveis. Senha inicial documentada no README."
            )
        )
