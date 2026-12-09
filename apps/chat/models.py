from typing import ClassVar

from django.conf import settings
from django.db import models
from django.utils import timezone

from apps.transmissoes.models import Canal, Transmissao


class Assinatura(models.Model):
    class Status(models.TextChoices):
        ATIVA = "ativa", "Ativa"
        CANCELADA = "cancelada", "Cancelada"
        AGUARDANDO = "aguardando", "Aguardando pagamento"

    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    canal = models.ForeignKey(Canal, on_delete=models.CASCADE)
    status = models.CharField(max_length=10, choices=Status.choices)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["usuario", "canal"], name="uma_assinatura_por_usuario_e_canal"
            ),
        )


class MensagemQuerySet(models.QuerySet):
    def visiveis(self):
        return self.filter(excluida_em__isnull=True)


class Mensagem(models.Model):
    transmissao = models.ForeignKey(
        Transmissao, on_delete=models.CASCADE, related_name="mensagens"
    )
    autor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    texto = models.TextField()
    enviada_em = models.DateTimeField(default=timezone.now, editable=False)
    destaque_inicio = models.DateTimeField(null=True, blank=True, editable=False)
    excluida_em = models.DateTimeField(null=True, blank=True, editable=False)

    objects = MensagemQuerySet.as_manager()

    class Meta:
        ordering: ClassVar[list[str]] = ["pk"]
        indexes: ClassVar[list[models.Index]] = [
            models.Index(
                fields=("transmissao", "destaque_inicio"), name="chat_destaque_por_live"
            )
        ]
