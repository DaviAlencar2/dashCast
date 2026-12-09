from django.urls import path

from . import views

app_name = "chat"

urlpatterns = [
    path("", views.ao_vivo, name="ao_vivo"),
    path("<int:transmissao_id>/", views.sala, name="sala"),
    path("<int:transmissao_id>/feed/", views.feed, name="feed"),
    path(
        "<int:transmissao_id>/mensagens/<int:mensagem_id>/excluir/",
        views.excluir,
        name="excluir",
    ),
]
