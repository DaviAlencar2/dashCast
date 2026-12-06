from django.contrib.auth.views import LogoutView
from django.urls import path

from .views import CadastroView, EntradaView

app_name = "contas"

urlpatterns = [
    path("cadastro/", CadastroView.as_view(), name="cadastro"),
    path("login/", EntradaView.as_view(), name="login"),
    path("sair/", LogoutView.as_view(), name="logout"),
]
