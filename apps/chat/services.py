from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from apps.transmissoes.locks import bloquear_transmissao, bloquear_usuarios
from apps.transmissoes.models import Transmissao
from apps.transmissoes.moderacao import timeout_ativo

from .models import Assinatura, Mensagem


def motivo_recusa(usuario, transmissao, agora=None):
    agora = agora or timezone.now()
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
    if timeout_ativo(usuario, transmissao.canal, agora):
        return "Você está sob timeout neste canal e não pode enviar mensagens."
    if transmissao.slow_ativo(agora):
        reinicio = transmissao.slow_reiniciado_em
        recentes = transmissao.mensagens.filter(
            autor=usuario, enviada_em__gt=agora - timedelta(seconds=10)
        )
        if reinicio is not None:
            if agora < reinicio + timedelta(seconds=10):
                return "Modo lento: aguarde 10 segundos entre mensagens."
            recentes = recentes.filter(enviada_em__gte=reinicio)
        if recentes.exists():
            return "Modo lento: aguarde 10 segundos entre mensagens."
    return None


def enviar_mensagem(usuario, transmissao_id, texto, *, agora=None):
    if not usuario.is_authenticated:
        raise PermissionDenied("Entre para enviar mensagens.")

    texto = texto.strip()
    if not texto:
        raise ValidationError("Escreva uma mensagem.")

    with transaction.atomic():
        bloquear_transmissao(transmissao_id)
        transmissao = Transmissao.objects.select_for_update().get(pk=transmissao_id)
        bloquear_usuarios(transmissao.canal_id, [usuario.pk])
        agora = agora or timezone.now()
        motivo = motivo_recusa(usuario, transmissao, agora)
        if motivo:
            raise ValidationError(motivo)
        return Mensagem.objects.create(
            transmissao=transmissao, autor=usuario, texto=texto, enviada_em=agora
        )
