from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import Canal, Transmissao
from .validators import validar_tempo_slow


def verificar_dono(usuario, canal):
    if not usuario.is_authenticated or usuario.pk != canal.dono_id:
        raise PermissionDenied("Você não tem permissão para alterar este canal.")


def criar_canal(usuario, *, nome):
    if not usuario.is_authenticated:
        raise PermissionDenied("Entre para criar seu canal.")
    canal = Canal(dono=usuario, nome=nome)
    canal.full_clean(validate_unique=False)
    try:
        with transaction.atomic():
            canal.save()
    except IntegrityError as erro:
        raise ValidationError("Você já possui um canal.") from erro
    return canal


def iniciar_transmissao(
    usuario,
    canal,
    *,
    nome,
    modo,
    tipo,
    tempo_slow_minutos=None,
    limite_super_chats_nao_assinante=None,
    limite_super_chats_assinante=None,
):
    verificar_dono(usuario, canal)
    validar_tempo_slow(tempo_slow_minutos)
    if Transmissao.objects.filter(canal=canal, encerrada_em__isnull=True).exists():
        raise ValidationError("Seu canal já possui uma transmissão ativa.")
    live = Transmissao(
        canal=canal,
        nome=nome,
        modo=modo,
        tipo=tipo,
        tempo_slow_minutos=tempo_slow_minutos,
    )
    if limite_super_chats_nao_assinante is not None:
        live.limite_super_chats_nao_assinante = limite_super_chats_nao_assinante
    if limite_super_chats_assinante is not None:
        live.limite_super_chats_assinante = limite_super_chats_assinante
    # A constraint do banco é a garantia final quando dois inícios disputam o canal.
    live.full_clean(validate_constraints=False)
    try:
        with transaction.atomic():
            live.save()
    except IntegrityError as erro:
        raise ValidationError("Seu canal já possui uma transmissão ativa.") from erro
    return live


def encerrar_transmissao(usuario, canal, transmissao_id=None):
    verificar_dono(usuario, canal)
    sessoes = Transmissao.objects.filter(canal=canal)
    if transmissao_id is not None:
        sessoes = sessoes.filter(pk=transmissao_id)
    # Atualização condicional preserva o primeiro encerramento mesmo em requisições simultâneas.
    if sessoes.filter(encerrada_em__isnull=True).update(encerrada_em=timezone.now()):
        return
    if sessoes.exists():
        raise ValidationError("Esta transmissão já foi encerrada. Operação recusada.")
    raise ValidationError("Não há transmissão ativa para encerrar. Operação recusada.")
