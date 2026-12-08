from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.utils import timezone

from .locks import bloquear_transmissao, bloquear_usuarios
from .models import Transmissao
from .moderacao import exigir_moderacao
from .validators import validar_tempo_slow


def configurar_slow(
    operador, transmissao_id, *, modo, tempo_slow_minutos=None, agora=None
):
    if not operador.is_authenticated:
        raise PermissionDenied("Entre para configurar a transmissão.")
    validar_tempo_slow(tempo_slow_minutos)
    if modo not in Transmissao.Modo.values:
        raise ValidationError("Modo inválido.")
    with transaction.atomic():
        bloquear_transmissao(transmissao_id)
        live = (
            Transmissao.objects.select_for_update(of=("self",))
            .select_related("canal")
            .get(pk=transmissao_id)
        )
        bloquear_usuarios(live.canal_id, [operador.pk])
        exigir_moderacao(operador, live.canal)
        if live.encerrada_em is not None:
            raise ValidationError("A transmissão foi encerrada.")
        live.modo = modo
        live.tempo_slow_minutos = tempo_slow_minutos
        live.slow_reiniciado_em = agora or timezone.now()
        live.full_clean(validate_unique=False, validate_constraints=False)
        live.save(update_fields=["modo", "tempo_slow_minutos", "slow_reiniciado_em"])
        return live
