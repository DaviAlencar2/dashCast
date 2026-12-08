from django.contrib.auth.hashers import make_password
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.chat.models import Assinatura, Mensagem
from apps.contas.models import Usuario
from apps.transmissoes.demonstracao import (
    CANAIS_DEMO,
    ESPECTADORES_DEMO,
    STREAMERS_DEMO,
)
from apps.transmissoes.models import Canal, Moderacao, Transmissao
from apps.transmissoes.moderacao import conceder_moderacao, seguir_canal
from apps.transmissoes.services import iniciar_transmissao


class Command(BaseCommand):
    help = "Prepara 60 espectadores adicionais e seis canais com lives, sem duplicar dados."

    @transaction.atomic
    def handle(self, *args, **options):
        senha = make_password("Dashcast123!")

        def conta(username):
            return Usuario.objects.get_or_create(
                username=username,
                defaults={
                    "nome_completo": username.replace("_", " ").title(),
                    "password": senha,
                },
            )[0]

        espectadores = [conta(username) for username in ESPECTADORES_DEMO]
        for indice, (nome, username) in enumerate(
            zip(CANAIS_DEMO, STREAMERS_DEMO, strict=True), start=1
        ):
            dono = conta(username)
            moderador = conta(
                "demo_moderador" if indice == 1 else f"demo_moderador_{indice:02}"
            )
            canal, _ = Canal.objects.get_or_create(dono=dono, defaults={"nome": nome})
            for usuario in [moderador, *espectadores]:
                seguir_canal(usuario, canal)
            if not Moderacao.objects.filter(usuario=moderador, canal=canal).exists():
                conceder_moderacao(dono, canal, moderador)
            assinantes = [espectadores[1], *espectadores[5::4]]
            for usuario in assinantes:
                Assinatura.objects.get_or_create(
                    usuario=usuario,
                    canal=canal,
                    defaults={"status": Assinatura.Status.ATIVA},
                )
            live = Transmissao.objects.filter(
                canal=canal, encerrada_em__isnull=True
            ).first()
            if live is None:
                live = iniciar_transmissao(
                    dono,
                    canal,
                    nome=f"Live — {nome}",
                    modo="normal",
                    tipo="normal" if indice <= 4 else "assinantes",
                )
            autores = espectadores[:26] if live.tipo == "normal" else assinantes[:7]
            for usuario in autores:
                Mensagem.objects.get_or_create(
                    transmissao=live,
                    autor=usuario,
                    texto=f"Olá! Sou @{usuario.username}, acompanhando {canal.nome}.",
                )
        self.stdout.write(
            self.style.SUCCESS(
                "Demonstração preparada: 60 espectadores adicionais, seis canais com lives e mensagens. Senha inicial no README."
            )
        )
