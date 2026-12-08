from typing import ClassVar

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
    slow_reiniciado_em = models.DateTimeField(null=True, blank=True, editable=False)

    def slow_ativo(self, agora=None):
        agora = agora or timezone.now()
        inicio = self.slow_reiniciado_em or self.iniciada_em
        return (
            self.encerrada_em is None
            and self.modo == self.Modo.SLOW
            and (
                self.tempo_slow_minutos is None
                or (agora - inicio).total_seconds() < self.tempo_slow_minutos * 60
            )
        )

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


class Seguimento(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    canal = models.ForeignKey(
        Canal, on_delete=models.CASCADE, related_name="seguimentos"
    )

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["usuario", "canal"], name="um_seguimento_por_canal"
            ),
        )


class Moderacao(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    canal = models.ForeignKey(
        Canal, on_delete=models.CASCADE, related_name="moderadores"
    )
    concedida_em = models.DateTimeField(default=timezone.now, editable=False)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["usuario", "canal"], name="uma_moderacao_por_canal"
            ),
        )


class Presenca(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    transmissao = models.ForeignKey(
        Transmissao, on_delete=models.CASCADE, related_name="presencas"
    )
    ultima_confirmacao = models.DateTimeField(default=timezone.now)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=["usuario", "transmissao"], name="uma_presenca_por_transmissao"
            ),
        )
        indexes = (models.Index(fields=["transmissao", "ultima_confirmacao"]),)


class TimeoutsQuerySet(models.QuerySet):
    def ativos(self, agora=None):
        idade = models.ExpressionWrapper(
            models.Value(agora or timezone.now()) - models.F("criada_em"),
            output_field=models.DurationField(),
        )
        return self.annotate(idade=idade).filter(
            models.Q(duracao__isnull=True) | models.Q(duracao__gt=models.F("idade"))
        )


class Timeout(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    canal = models.ForeignKey(Canal, on_delete=models.CASCADE, related_name="timeouts")
    criada_em = models.DateTimeField(default=timezone.now, editable=False)
    duracao = models.DurationField(null=True, blank=True)
    objects = TimeoutsQuerySet.as_manager()

    def esta_ativo(self, agora):
        return self.duracao is None or agora - self.criada_em < self.duracao

    @property
    def ativo(self):
        return self.esta_ativo(timezone.now())


class ChaveConcorrencia(models.Model):
    # Registro estável: não apagar/reutilizar enquanto o recurso existir.
    recurso = models.CharField(max_length=200, unique=True)


class Aviso(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    texto = models.TextField()
    criado_em = models.DateTimeField(default=timezone.now, editable=False)
    recebido_em = models.DateTimeField(null=True, blank=True, editable=False)

    class Meta:
        ordering: ClassVar[list[str]] = ["pk"]
        indexes = (models.Index(fields=["usuario", "id"]),)
