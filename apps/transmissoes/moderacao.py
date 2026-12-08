from datetime import timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from .locks import bloquear_transmissao, bloquear_usuarios
from .models import Aviso, Moderacao, Presenca, Seguimento, Timeout, Transmissao
from .services import verificar_dono


def pode_moderar(usuario, canal):
    return usuario.is_authenticated and (
        usuario.pk == canal.dono_id
        or Moderacao.objects.filter(usuario=usuario, canal=canal).exists()
    )


def exigir_moderacao(usuario, canal):
    if not pode_moderar(usuario, canal):
        raise PermissionDenied("Você não tem permissão para moderar este canal.")


def seguir_canal(usuario, canal):
    if not usuario.is_authenticated:
        raise PermissionDenied("Entre para seguir um canal.")
    return Seguimento.objects.get_or_create(usuario=usuario, canal=canal)[0]


def timeout_ativo(usuario, canal, agora=None):
    return Timeout.objects.filter(usuario=usuario, canal=canal).ativos(agora).exists()


def conceder_moderacao(operador, canal, usuario, *, agora=None):
    verificar_dono(operador, canal)
    with transaction.atomic():
        bloquear_usuarios(canal.pk, [operador.pk, usuario.pk])
        agora = agora or timezone.now()
        if usuario.pk == canal.dono_id:
            raise ValidationError("O dono já possui os poderes de moderação.")
        if not Seguimento.objects.filter(usuario=usuario, canal=canal).exists():
            raise ValidationError("Escolha um usuário que segue este canal.")
        if timeout_ativo(usuario, canal, agora):
            raise ValidationError(
                "Remova ou aguarde o timeout antes de conceder moderação."
            )
        if Moderacao.objects.filter(usuario=usuario, canal=canal).exists():
            raise ValidationError("Este usuário já é moderador do canal.")
        vinculo = Moderacao.objects.create(
            usuario=usuario, canal=canal, concedida_em=agora
        )
        Aviso.objects.create(
            usuario=usuario,
            texto=f"Você recebeu permissão de moderação no canal {canal.nome}.",
        )
        return vinculo


def revogar_moderacao(operador, canal, usuario):
    verificar_dono(operador, canal)
    with transaction.atomic():
        bloquear_usuarios(canal.pk, [operador.pk, usuario.pk])
        apagados, _ = Moderacao.objects.filter(usuario=usuario, canal=canal).delete()
        if not apagados:
            raise ValidationError("Este usuário não é moderador do canal.")
        Aviso.objects.create(
            usuario=usuario,
            texto=f"Sua permissão de moderação no canal {canal.nome} foi revogada.",
        )


def confirmar_presenca(usuario, transmissao, *, agora=None):
    if not usuario.is_authenticated:
        raise PermissionDenied("Entre para participar da transmissão.")
    if transmissao.encerrada_em is not None:
        return None
    agora = agora or timezone.now()
    presenca, _ = Presenca.objects.get_or_create(
        usuario=usuario,
        transmissao=transmissao,
        defaults={"ultima_confirmacao": agora},
    )
    Presenca.objects.filter(pk=presenca.pk, ultima_confirmacao__lt=agora).update(
        ultima_confirmacao=agora
    )
    presenca.refresh_from_db()
    return presenca


def aplicar_timeout(operador, transmissao_id, usuario, *, minutos=None, agora=None):
    if not operador.is_authenticated:
        raise PermissionDenied("Entre para moderar.")
    if minutos is not None and type(minutos) is not int:
        raise ValidationError(
            "Informe minutos inteiros ou deixe vazio para permanente."
        )
    try:
        duracao = None if minutos is None else timedelta(minutes=minutos)
    except OverflowError as erro:
        raise ValidationError("Duração fora do limite técnico suportado.") from erro
    with transaction.atomic():
        bloquear_transmissao(transmissao_id)
        live = (
            Transmissao.objects.select_for_update(of=("self",))
            .select_related("canal")
            .get(pk=transmissao_id)
        )
        bloquear_usuarios(live.canal_id, [operador.pk, usuario.pk])
        exigir_moderacao(operador, live.canal)
        agora = agora or timezone.now()
        if live.encerrada_em is not None:
            raise ValidationError("A transmissão foi encerrada.")
        if pode_moderar(usuario, live.canal):
            raise ValidationError(
                "Não é permitido silenciar o dono, um moderador ou a si próprio."
            )
        if not Presenca.objects.filter(
            usuario=usuario,
            transmissao=live,
            ultima_confirmacao__gt=agora - timedelta(seconds=5),
        ).exists():
            raise ValidationError(
                "Este espectador não está participando da transmissão."
            )
        if timeout_ativo(usuario, live.canal, agora):
            raise ValidationError(
                "Este espectador já possui timeout ativo neste canal."
            )
        puni = Timeout.objects.create(
            usuario=usuario, canal=live.canal, duracao=duracao, criada_em=agora
        )
        prazo = "permanente" if minutos is None else f"de {minutos} minutos"
        Aviso.objects.create(
            usuario=usuario,
            texto=f"Você recebeu um timeout {prazo} no canal {live.canal.nome}.",
        )
        return puni


def remover_timeout(operador, timeout_id, *, agora=None):
    if not operador.is_authenticated:
        raise PermissionDenied("Entre para moderar.")
    puni = Timeout.objects.select_related("canal").get(pk=timeout_id)
    with transaction.atomic():
        bloquear_usuarios(puni.canal_id, [operador.pk, puni.usuario_id])
        exigir_moderacao(operador, puni.canal)
        puni.refresh_from_db()
        agora = agora or timezone.now()
        if not puni.esta_ativo(agora):
            raise ValidationError("Este timeout já expirou ou foi removido.")
        puni.duracao = agora - puni.criada_em
        puni.save(update_fields=["duracao"])
        return puni
