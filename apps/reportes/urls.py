from django.urls import path

from . import views

app_name = "reportes"

urlpatterns = [
    path("<int:transmissao_id>/", views.lista, name="lista"),
    path("<int:transmissao_id>/<int:mensagem_id>/", views.criar, name="criar"),
]
