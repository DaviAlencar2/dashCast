from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import formats
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.transmissoes.consultas import contexto_moderacao_chat
from apps.transmissoes.models import Transmissao
from apps.transmissoes.moderacao import confirmar_presenca, pode_moderar

from .forms import MensagemForm
from .services import enviar_mensagem, motivo_recusa


@login_required
@require_safe
def ao_vivo(request):
    transmissoes = (
        Transmissao.objects.filter(encerrada_em__isnull=True)
        .select_related("canal")
        .order_by("-iniciada_em", "-pk")
    )
    return render(request, "chat/ao_vivo.html", {"transmissoes": transmissoes})


@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def sala(request, transmissao_id):
    transmissao = get_object_or_404(
        Transmissao.objects.select_related("canal"), pk=transmissao_id
    )
    confirmar_presenca(request.user, transmissao)
    form = MensagemForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            enviar_mensagem(request.user, transmissao_id, form.cleaned_data["texto"])
        except Transmissao.DoesNotExist as erro:
            raise Http404 from erro
        except ValidationError as erro:
            form.add_error(None, erro)
            transmissao.refresh_from_db()
        else:
            return redirect("chat:sala", transmissao_id=transmissao_id)

    moderador = pode_moderar(request.user, transmissao.canal)
    busca = request.GET.get("q", "").strip()
    return render(
        request,
        "chat/sala.html",
        {
            "transmissao": transmissao,
            "mensagens": transmissao.mensagens.select_related("autor"),
            "form": form,
            "motivo": motivo_recusa(request.user, transmissao),
            "pode_moderar": moderador,
            "slow": transmissao.slow_ativo(),
            "busca": busca,
            **(contexto_moderacao_chat(transmissao, busca) if moderador else {}),
        },
        status=400 if request.method == "POST" else 200,
    )


@login_required
@require_safe
@never_cache
def feed(request, transmissao_id):
    transmissao = get_object_or_404(Transmissao, pk=transmissao_id)
    apos = request.GET.get("apos", "0")
    if len(apos) > 19 or not apos.isascii() or not apos.isdecimal():
        return JsonResponse({"erro": "Cursor inválido."}, status=400)

    confirmar_presenca(request.user, transmissao)
    moderador = pode_moderar(request.user, transmissao.canal)
    motivo = motivo_recusa(request.user, transmissao)
    mensagens = transmissao.mensagens.filter(pk__gt=int(apos)).select_related("autor")
    return JsonResponse(
        {
            "ativa": transmissao.encerrada_em is None,
            "motivo": motivo,
            "pode_enviar": motivo is None,
            "slow": transmissao.slow_ativo(),
            "moderacao_html": render_to_string(
                "chat/moderacao.html",
                contexto_moderacao_chat(transmissao, request.GET.get("q", "").strip()),
                request=request,
            )
            if moderador
            else None,
            "mensagens": [
                {
                    "id": str(mensagem.pk),
                    "autor": mensagem.autor.username,
                    "autor_id": str(mensagem.autor_id),
                    "timeout_url": reverse(
                        "transmissoes:timeout", args=[transmissao.pk, mensagem.autor_id]
                    )
                    if moderador
                    else None,
                    "texto": mensagem.texto,
                    "hora": formats.date_format(mensagem.enviada_em, "H:i"),
                    "reporte_url": reverse(
                        "reportes:criar", args=[transmissao.pk, mensagem.pk]
                    ),
                }
                for mensagem in mensagens
            ],
        }
    )
