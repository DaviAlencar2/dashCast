import time
from itertools import count

from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.contas.models import Usuario
from apps.transmissoes.demonstracao import ESPECTADORES_DEMO, STREAMERS_DEMO
from apps.transmissoes.models import Presenca, Transmissao


class Command(BaseCommand):
    help = "Renova a presença apenas das contas fictícias nas lives de demonstração."

    def add_arguments(self, parser):
        parser.add_argument(
            "--ciclos", type=int, help="Quantidade de ciclos; vazio executa até Ctrl+C."
        )

    def handle(self, *args, **options):
        ciclos = options["ciclos"]
        if ciclos is not None and ciclos < 1:
            raise CommandError("Informe pelo menos um ciclo.")
        try:
            for ciclo in count(1):
                usuarios = list(
                    Usuario.objects.filter(username__in=ESPECTADORES_DEMO).values_list(
                        "pk", flat=True
                    )
                )
                lives = list(
                    Transmissao.objects.filter(
                        canal__dono__username__in=STREAMERS_DEMO,
                        encerrada_em__isnull=True,
                    ).values_list("pk", flat=True)
                )
                agora = timezone.now()
                Presenca.objects.bulk_create(
                    [
                        Presenca(
                            usuario_id=usuario,
                            transmissao_id=live,
                            ultima_confirmacao=agora,
                        )
                        for live in lives
                        for usuario in usuarios
                    ],
                    ignore_conflicts=True,
                )
                Presenca.objects.filter(
                    usuario_id__in=usuarios,
                    transmissao_id__in=lives,
                    ultima_confirmacao__lt=agora,
                ).update(ultima_confirmacao=agora)
                self.stdout.write(f"Ciclo {ciclo}: presença fictícia atualizada.")
                if ciclos is not None and ciclo >= ciclos:
                    break
                time.sleep(2)
        except KeyboardInterrupt:
            self.stdout.write(
                "Simulação encerrada. As presenças expiram em 5 segundos."
            )
