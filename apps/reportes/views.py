from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST, require_safe

from apps.chat.models import Mensagem
from apps.transmissoes.models import Transmissao
from apps.transmissoes.moderacao import exigir_moderacao

from .models import Reporte


@login_required
@require_POST
def criar(request, transmissao_id, mensagem_id):
    mensagem = get_object_or_404(
        Mensagem, pk=mensagem_id, transmissao_id=transmissao_id
    )
    _, criado = Reporte.objects.get_or_create(mensagem=mensagem, usuario=request.user)
    if criado:
        messages.success(request, "Reporte enviado.")
    else:
        messages.info(request, "Você já reportou esta mensagem.")
    return redirect("chat:sala", transmissao_id=transmissao_id)


@login_required
@require_safe
@never_cache
def lista(request, transmissao_id):
    transmissao = get_object_or_404(
        Transmissao.objects.select_related("canal"), pk=transmissao_id
    )
    exigir_moderacao(request.user, transmissao.canal)
    reportes = Reporte.objects.filter(mensagem__transmissao=transmissao).select_related(
        "mensagem__autor", "usuario"
    )
    return render(
        request,
        "reportes/lista.html",
        {"transmissao": transmissao, "reportes": reportes},
    )
