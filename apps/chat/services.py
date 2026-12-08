from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from apps.transmissoes.locks import bloquear_transmissao, bloquear_usuarios
from apps.transmissoes.models import Transmissao
from apps.transmissoes.moderacao import timeout_ativo

from .models import Assinatura, Mensagem

VAGAS_CARROSSEL = 3
DURACAO_DESTAQUE = timedelta(seconds=30)


def motivo_recusa(usuario, transmissao, agora=None, *, super_chat=False):
    agora = agora or timezone.now()
    if transmissao.encerrada_em is not None:
        return "A transmissão foi encerrada. O chat está disponível para leitura."
    restrita = transmissao.tipo == Transmissao.Tipo.ASSINANTES
    assinatura_ativa = (restrita or super_chat) and Assinatura.objects.filter(
        usuario=usuario,
        canal_id=transmissao.canal_id,
        status=Assinatura.Status.ATIVA,
    ).exists()
    if restrita and not assinatura_ativa:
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
    if super_chat:
        limite = (
            transmissao.limite_super_chats_assinante
            if assinatura_ativa
            else transmissao.limite_super_chats_nao_assinante
        )
        enviados = transmissao.mensagens.filter(
            autor=usuario, destaque_inicio__isnull=False
        ).count()
        if enviados >= limite:
            return (
                f"Você atingiu seu limite de Super Chats nesta transmissão ({limite})."
            )
    return None


def destaques_ativos(transmissao, agora=None):
    if transmissao.encerrada_em is not None:
        return []

    agora = agora or timezone.now()
    return (
        transmissao.mensagens.filter(
            destaque_inicio__gt=agora - DURACAO_DESTAQUE, destaque_inicio__lte=agora
        )
        .select_related("autor")
        .order_by("destaque_inicio", "pk")
    )


def _reservar_destaque(transmissao, agora):
    horarios = list(
        transmissao.mensagens.filter(destaque_inicio__gt=agora - DURACAO_DESTAQUE)
        .order_by("-destaque_inicio", "-pk")
        .values_list("destaque_inicio", flat=True)[:VAGAS_CARROSSEL]
    )
    if len(horarios) < VAGAS_CARROSSEL:
        return agora

    # A mensagem que entrou primeiro entre as três últimas reservas libera a próxima vaga.
    return horarios[-1] + DURACAO_DESTAQUE


def enviar_mensagem(usuario, transmissao_id, texto, *, agora=None, super_chat=False):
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
        motivo = motivo_recusa(usuario, transmissao, agora, super_chat=super_chat)
        if motivo:
            raise ValidationError(motivo)
        return Mensagem.objects.create(
            transmissao=transmissao,
            autor=usuario,
            texto=texto,
            enviada_em=agora,
            destaque_inicio=_reservar_destaque(transmissao, agora)
            if super_chat
            else None,
        )
