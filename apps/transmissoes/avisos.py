import time

from django.db import close_old_connections, connection
from django.template.loader import render_to_string

from .models import Aviso


def cursor_valido(valor):
    return (
        len(valor) <= 19
        and valor.isascii()
        and valor.isdecimal()
        and int(valor) <= 9223372036854775807
    )


def eventos(usuario_id):
    # Recibos e IDs vistos independem da ordem de commit das transações.
    # Um ID menor pode ficar visível depois de um ID maior de outro canal.
    vistos = set()
    try:
        for _ in range(20):
            if not connection.in_atomic_block:
                close_old_connections()
            pendentes = list(
                Aviso.objects.filter(
                    usuario_id=usuario_id,
                    recebido_em__isnull=True,
                )
                .exclude(pk__in=vistos)
                .order_by("pk")[:100]
            )
            if not pendentes:
                yield ": conectado\n\n"
            for aviso in pendentes:
                html = render_to_string(
                    "transmissoes/aviso.html", {"aviso": aviso}
                ).strip()
                dados = "\n".join(f"data: {linha}" for linha in html.splitlines())
                yield f"id: {aviso.pk}\nevent: aviso\n{dados}\n\n"
                vistos.add(aviso.pk)
            time.sleep(1)
    finally:
        if not connection.in_atomic_block:
            close_old_connections()
