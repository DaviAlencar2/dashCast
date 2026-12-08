from django.urls import path

from . import views
from . import views_moderacao as moderacao

app_name = "transmissoes"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("sobre/", views.sobre, name="sobre"),
    path("canais/", moderacao.canais, name="canais"),
    path("canal/<int:canal_id>/seguir/", moderacao.seguir, name="seguir"),
    path("canal/<int:canal_id>/gerenciar/", moderacao.gerenciar, name="gerenciar"),
    path(
        "canal/<int:canal_id>/moderacao/<int:usuario_id>/conceder/",
        moderacao.alterar_moderacao,
        {"conceder": True},
        name="conceder",
    ),
    path(
        "canal/<int:canal_id>/moderacao/<int:usuario_id>/revogar/",
        moderacao.alterar_moderacao,
        {"conceder": False},
        name="revogar",
    ),
    path(
        "transmissao/<int:transmissao_id>/usuario/<int:usuario_id>/timeout/",
        moderacao.timeout,
        name="timeout",
    ),
    path(
        "timeout/<int:timeout_id>/remover/",
        moderacao.retirar_timeout,
        name="remover_timeout",
    ),
    path("transmissao/<int:transmissao_id>/slow/", moderacao.slow, name="slow"),
    path("avisos/", moderacao.avisos, name="avisos"),
    path(
        "avisos/<int:aviso_id>/receber/", moderacao.receber_aviso, name="receber_aviso"
    ),
    path("canal/", views.meu_canal, name="canal"),
    path("canal/criar/", views.novo_canal, name="criar_canal"),
    path("canal/<int:canal_id>/iniciar/", views.iniciar, name="iniciar"),
    path(
        "canal/<int:canal_id>/transmissao/<int:transmissao_id>/encerrar/",
        views.encerrar,
        name="encerrar",
    ),
]
