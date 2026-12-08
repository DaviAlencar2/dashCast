from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST, require_safe

from .forms import CanalForm, TransmissaoForm
from .models import Canal
from .services import (
    criar_canal,
    encerrar_transmissao,
    iniciar_transmissao,
    verificar_dono,
)


@require_safe
def inicio(request):
    if (
        request.user.is_authenticated
        and Canal.objects.filter(dono=request.user).exists()
    ):
        return redirect("transmissoes:canal")
    return render(request, "transmissoes/inicio.html")


@require_safe
def sobre(request):
    return render(request, "transmissoes/sobre.html")


@login_required
def novo_canal(request):
    if Canal.objects.filter(dono=request.user).exists():
        messages.warning(request, "Você já possui um canal.")
        return redirect("transmissoes:canal")
    form = CanalForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            criar_canal(request.user, **form.cleaned_data)
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(
                request, "Canal criado. Você já pode iniciar sua transmissão."
            )
            return redirect("transmissoes:canal")
    return render(request, "transmissoes/canal_form.html", {"form": form})


@login_required
def meu_canal(request):
    canal = Canal.objects.filter(dono=request.user).first()
    if canal is None:
        return redirect("transmissoes:inicio")
    sessoes = canal.transmissoes.order_by("-iniciada_em", "-pk")
    ativa = sessoes.filter(encerrada_em__isnull=True).first()
    return render(
        request,
        "transmissoes/canal.html",
        {
            "canal": canal,
            "ativa": ativa,
            "slow": ativa.slow_ativo() if ativa else False,
            "encerradas": sessoes.filter(encerrada_em__isnull=False),
        },
    )


@login_required
def iniciar(request, canal_id):
    canal = get_object_or_404(Canal, pk=canal_id)
    verificar_dono(request.user, canal)
    if canal.transmissoes.filter(encerrada_em__isnull=True).exists():
        messages.warning(request, "Seu canal já possui uma transmissão ativa.")
        return redirect("transmissoes:canal")
    form = TransmissaoForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            iniciar_transmissao(request.user, canal, **form.cleaned_data)
        except ValidationError as erro:
            form.add_error(None, erro)
        else:
            messages.success(request, "Transmissão iniciada.")
            return redirect("transmissoes:canal")
    return render(
        request, "transmissoes/transmissao_form.html", {"form": form, "canal": canal}
    )


@login_required
@require_POST
def encerrar(request, canal_id, transmissao_id):
    canal = get_object_or_404(Canal, pk=canal_id)
    try:
        encerrar_transmissao(request.user, canal, transmissao_id)
    except ValidationError as erro:
        return render(
            request,
            "transmissoes/recusa.html",
            {"motivo": " ".join(erro.messages)},
            status=409,
        )
    messages.success(request, "Transmissão encerrada.")
    return redirect("transmissoes:canal")


def sem_permissao(request, exception):
    return render(request, "403.html", {"motivo": str(exception)}, status=403)
