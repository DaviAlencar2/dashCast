from django.core.exceptions import ValidationError


def validar_tempo_slow(valor):
    if valor is not None and (type(valor) is not int or valor < 1):
        raise ValidationError("Informe um número inteiro de minutos, a partir de 1.")
