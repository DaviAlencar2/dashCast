from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from apps.transmissoes.models import Transmissao

from .models import Assinatura, Mensagem


def motivo_recusa(usuario, transmissao):
    if transmissao.encerrada_em is not None:
        return "A transmissão foi encerrada. O chat está disponível para leitura."
    if (
        transmissao.tipo == Transmissao.Tipo.ASSINANTES
        and not Assinatura.objects.filter(
            usuario=usuario,
            canal_id=transmissao.canal_id,
            status=Assinatura.Status.ATIVA,
        ).exists()
    ):
        return "Apenas assinantes ativos deste canal podem enviar mensagens."
    return None


def enviar_mensagem(usuario, transmissao_id, texto):
    if not usuario.is_authenticated:
        raise PermissionDenied("Entre para enviar mensagens.")

    texto = texto.strip()
    if not texto:
        raise ValidationError("Escreva uma mensagem.")

    with transaction.atomic():
        # SQLite usa BEGIN IMMEDIATE. Nos bancos com lock de linha, o UPDATE
        # de encerramento disputa o mesmo registro com select_for_update().
        transmissao = Transmissao.objects.select_for_update().get(pk=transmissao_id)
        motivo = motivo_recusa(usuario, transmissao)
        if motivo:
            raise ValidationError(motivo)
        return Mensagem.objects.create(
            transmissao=transmissao, autor=usuario, texto=texto
        )
