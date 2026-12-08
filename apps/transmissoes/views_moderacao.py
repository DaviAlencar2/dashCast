from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import HttpResponse, JsonResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from .avisos import cursor_valido, eventos
from .forms import SlowForm, TimeoutForm
from .models import Aviso, Canal, Presenca, Seguimento, Timeout, Transmissao
from .moderacao import (
    aplicar_timeout,
    conceder_moderacao,
    exigir_moderacao,
    remover_timeout,
    revogar_moderacao,
    seguir_canal,
)
from .services import verificar_dono
from .slow import configurar_slow


@login_required
@require_GET
def canais(request):
    return render(
        request,
        "transmissoes/canais.html",
        {
            "canais": Canal.objects.select_related("dono").order_by("nome", "pk"),
            "seguidos": set(
                Seguimento.objects.filter(usuario=request.user).values_list(
                    "canal_id", flat=True
                )
            ),
            "gerenciaveis": set(
                Canal.objects.filter(
                    Q(dono=request.user) | Q(moderadores__usuario=request.user)
                ).values_list("pk", flat=True)
            ),
        },
    )


@login_required
@require_POST
def seguir(request, canal_id):
    seguir_canal(request.user, get_object_or_404(Canal, pk=canal_id))
    messages.success(request, "Você está seguindo este canal.")
    return redirect("transmissoes:canais")


@login_required
@require_GET
def gerenciar(request, canal_id):
    canal = get_object_or_404(Canal, pk=canal_id)
    exigir_moderacao(request.user, canal)
    agora = timezone.now()
    ativa = canal.transmissoes.filter(encerrada_em__isnull=True).first()
    busca = request.GET.get("q", "").strip()
    filtro = Q(usuario__username__icontains=busca) | Q(
        usuario__nome_completo__icontains=busca
    )
    return render(
        request,
        "transmissoes/gerenciar.html",
        {
            "canal": canal,
            "ativa": ativa,
            "busca": busca,
            "dono": request.user.pk == canal.dono_id,
            "slow": ativa.slow_ativo(agora) if ativa else False,
            "seguidores": canal.seguimentos.filter(filtro)
            .select_related("usuario")
            .order_by("usuario__username"),
            "moderadores": canal.moderadores.select_related("usuario").order_by(
                "usuario__username"
            ),
            "participantes": Presenca.objects.filter(
                transmissao=ativa,
                ultima_confirmacao__gt=agora - timedelta(seconds=5),
            )
            .filter(filtro)
            .select_related("usuario")
            .order_by("usuario__username")
            if ativa
            else [],
            "timeouts": Timeout.objects.filter(canal=canal)
            .ativos(agora)
            .select_related("usuario"),
        },
    )


@login_required
@require_POST
def alterar_moderacao(request, canal_id, usuario_id, conceder):
    canal = get_object_or_404(Canal, pk=canal_id)
    verificar_dono(request.user, canal)
    usuario = get_object_or_404(get_user_model(), pk=usuario_id)
    operacao = conceder_moderacao if conceder else revogar_moderacao
    try:
        operacao(request.user, canal, usuario)
    except ValidationError as erro:
        return render(
            request,
            "transmissoes/recusa.html",
            {"motivo": " ".join(erro.messages)},
            status=409,
        )
    messages.success(request, "Permissão de moderação atualizada.")
    return redirect("transmissoes:gerenciar", canal_id=canal.pk)


@login_required
@require_http_methods(["GET", "POST"])
def timeout(request, transmissao_id, usuario_id):
    live = get_object_or_404(
        Transmissao.objects.select_related("canal"), pk=transmissao_id
    )
    exigir_moderacao(request.user, live.canal)
    usuario = get_object_or_404(get_user_model(), pk=usuario_id)
    form = TimeoutForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            aplicar_timeout(request.user, live.pk, usuario, **form.cleaned_data)
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(request, "Timeout aplicado.")
            return redirect("transmissoes:gerenciar", canal_id=live.canal_id)
    return render(
        request,
        "transmissoes/moderacao_form.html",
        {
            "form": form,
            "titulo": f"Timeout de @{usuario.username}",
            "canal": live.canal,
        },
        status=400 if request.method == "POST" else 200,
    )


@login_required
@require_POST
def retirar_timeout(request, timeout_id):
    puni = get_object_or_404(Timeout, pk=timeout_id)
    try:
        remover_timeout(request.user, puni.pk)
    except ValidationError as erro:
        return render(
            request,
            "transmissoes/recusa.html",
            {"motivo": " ".join(erro.messages)},
            status=409,
        )
    messages.success(
        request, "Timeout removido. O registro foi preservado no histórico."
    )
    return redirect("transmissoes:gerenciar", canal_id=puni.canal_id)


@login_required
@require_http_methods(["GET", "POST"])
def slow(request, transmissao_id):
    live = get_object_or_404(
        Transmissao.objects.select_related("canal"), pk=transmissao_id
    )
    exigir_moderacao(request.user, live.canal)
    form = SlowForm(
        request.POST if request.method == "POST" else None,
        initial={
            "modo": Transmissao.Modo.SLOW
            if live.slow_ativo()
            else Transmissao.Modo.NORMAL,
            "tempo_slow_minutos": live.tempo_slow_minutos,
        },
    )
    if request.method == "POST" and form.is_valid():
        try:
            configurar_slow(request.user, live.pk, **form.cleaned_data)
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(request, "Modo do chat atualizado.")
            return redirect("transmissoes:gerenciar", canal_id=live.canal_id)
    return render(
        request,
        "transmissoes/moderacao_form.html",
        {
            "form": form,
            "titulo": "Configurar modo lento",
            "canal": live.canal,
        },
        status=400 if request.method == "POST" else 200,
    )


@login_required
@require_GET
@never_cache
def avisos(request):
    cursor = request.headers.get("Last-Event-ID", request.GET.get("apos", "0"))
    if not cursor_valido(cursor):
        return JsonResponse({"erro": "Cursor inválido."}, status=400)
    resposta = StreamingHttpResponse(
        eventos(request.user.pk), content_type="text/event-stream"
    )
    resposta["Cache-Control"] = "no-store"
    resposta["X-Accel-Buffering"] = "no"
    return resposta


@login_required
@require_POST
def receber_aviso(request, aviso_id):
    Aviso.objects.filter(
        pk=aviso_id, usuario=request.user, recebido_em__isnull=True
    ).update(recebido_em=timezone.now())
    return HttpResponse(status=204)
