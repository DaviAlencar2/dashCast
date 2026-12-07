from django.contrib import messages
from django.contrib.auth.views import LoginView
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView

from .forms import CadastroForm


class CadastroView(CreateView):
    form_class = CadastroForm
    template_name = "contas/cadastro.html"
    success_url = reverse_lazy("contas:login")

    def form_valid(self, form):
        resposta = super().form_valid(form)
        messages.success(self.request, "Conta criada. Entre para continuar.")
        return resposta


class EntradaView(LoginView):
    template_name = "contas/login.html"

    def get_success_url(self):
        destino = super().get_success_url()
        if destino == reverse("transmissoes:inicio"):
            rota = (
                "transmissoes:canal"
                if hasattr(self.request.user, "canal")
                else "transmissoes:inicio"
            )
            return reverse(rota)
        return destino
