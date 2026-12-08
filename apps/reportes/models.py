from django.conf import settings
from django.db import models


class Reporte(models.Model):
    mensagem = models.ForeignKey(
        "chat.Mensagem", on_delete=models.CASCADE, related_name="reportes"
    )
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-criado_em", "-pk")
        constraints = (
            models.UniqueConstraint(
                fields=("mensagem", "usuario"), name="um_reporte_por_usuario_e_mensagem"
            ),
        )
