from django.db import NotSupportedError, connection
from django.db.transaction import TransactionManagementError

from .models import ChaveConcorrencia


def bloquear_recursos(recursos):
    if connection.vendor != "postgresql":
        raise NotSupportedError("A moderação e o envio do chat exigem PostgreSQL.")
    if not connection.in_atomic_block:
        raise TransactionManagementError("O advisory lock exige uma transação.")
    for recurso in sorted(set(recursos)):
        chave, _ = ChaveConcorrencia.objects.get_or_create(recurso=recurso)
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(%s)", [chave.pk])


def bloquear_transmissao(transmissao_id):
    bloquear_recursos([f"transmissao:{transmissao_id}"])


def bloquear_usuarios(canal_id, usuarios):
    bloquear_recursos(
        f"canal:{canal_id}:usuario:{usuario_id}" for usuario_id in usuarios
    )
