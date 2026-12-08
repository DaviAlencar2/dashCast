from datetime import timedelta

from django.db.models import Exists, OuterRef, Q
from django.utils import timezone

from .models import Moderacao, Presenca, Timeout


def contexto_moderacao_chat(transmissao, busca="", *, agora=None):
    agora = agora or timezone.now()
    busca = busca.strip().removeprefix("@")
    moderadores = Moderacao.objects.filter(canal_id=transmissao.canal_id).values(
        "usuario_id"
    )
    punicoes = Timeout.objects.filter(canal_id=transmissao.canal_id).ativos(agora)
    participantes = (
        Presenca.objects.filter(
            transmissao=transmissao,
            ultima_confirmacao__gt=agora - timedelta(seconds=5),
        )
        .exclude(usuario_id=transmissao.canal.dono_id)
        .exclude(usuario_id__in=moderadores)
        .filter(
            Q(usuario__username__icontains=busca)
            | Q(usuario__nome_completo__icontains=busca)
        )
        .annotate(em_timeout=Exists(punicoes.filter(usuario_id=OuterRef("usuario_id"))))
        .select_related("usuario")
        .order_by("usuario__username")
        if transmissao.encerrada_em is None
        else Presenca.objects.none()
    )
    return {
        "transmissao": transmissao,
        "participantes": participantes,
        "timeouts": punicoes.select_related("usuario").order_by("usuario__username"),
    }
