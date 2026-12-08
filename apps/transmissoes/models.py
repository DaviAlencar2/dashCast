from django.conf import settings
from django.db import models
from django.utils import timezone

from .validators import validar_tempo_slow


class Canal(models.Model):
    nome = models.CharField("nome do canal", max_length=255)
    dono = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="canal"
    )


class Transmissao(models.Model):
    class Modo(models.TextChoices):
        NORMAL = "normal", "Normal"
        SLOW = "slow", "Slow"

    class Tipo(models.TextChoices):
        NORMAL = "normal", "Normal"
        ASSINANTES = "assinantes", "Apenas para assinantes"

    canal = models.ForeignKey(
        Canal, on_delete=models.CASCADE, related_name="transmissoes"
    )
    nome = models.CharField("nome da transmissão", max_length=255)
    modo = models.CharField("modo", max_length=10, choices=Modo.choices)
    tempo_slow_minutos = models.PositiveBigIntegerField(
        "tempo do slow (minutos)",
        null=True,
        blank=True,
        validators=[validar_tempo_slow],
    )
    tipo = models.CharField("tipo", max_length=20, choices=Tipo.choices)
    limite_super_chats_nao_assinante = models.PositiveIntegerField(
        "Limite de Super Chats por não assinante", default=1
    )
    limite_super_chats_assinante = models.PositiveIntegerField(
        "Limite de Super Chats por assinante ativo", default=2
    )
    iniciada_em = models.DateTimeField(default=timezone.now, editable=False)
    encerrada_em = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["canal"],
                condition=models.Q(encerrada_em__isnull=True),
                name="uma_transmissao_ativa_por_canal",
            ),
            models.CheckConstraint(
                condition=models.Q(tempo_slow_minutos__isnull=True)
                | models.Q(tempo_slow_minutos__gte=1),
                name="tempo_slow_minimo_um",
            ),
        )
