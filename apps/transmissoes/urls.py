from django.urls import path

from . import views

app_name = "transmissoes"

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("sobre/", views.sobre, name="sobre"),
    path("canal/", views.meu_canal, name="canal"),
    path("canal/criar/", views.novo_canal, name="criar_canal"),
    path("canal/<int:canal_id>/iniciar/", views.iniciar, name="iniciar"),
    path(
        "canal/<int:canal_id>/transmissao/<int:transmissao_id>/encerrar/",
        views.encerrar,
        name="encerrar",
    ),
]
