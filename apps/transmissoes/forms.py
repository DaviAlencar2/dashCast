import re

from django import forms

from .models import Canal, Transmissao


class MinutosField(forms.IntegerField):
    def to_python(self, value):
        if value not in self.empty_values and not re.fullmatch(
            r"[+-]?[0-9]+", str(value).strip()
        ):
            raise forms.ValidationError(
                "Informe minutos inteiros, sem valores fracionários."
            )
        return super().to_python(value)


class CanalForm(forms.ModelForm):
    class Meta:
        model = Canal
        fields = ("nome",)


class TransmissaoForm(forms.ModelForm):
    tempo_slow_minutos = MinutosField(
        label="Tempo do slow (minutos)",
        min_value=1,
        required=False,
        help_text="Opcional. Use minutos inteiros, a partir de 1. Deixe vazio para não definir um tempo.",
    )

    class Meta:
        model = Transmissao
        fields = ("nome", "modo", "tempo_slow_minutos", "tipo")


class TimeoutForm(forms.Form):
    minutos = MinutosField(
        label="Duração (minutos)",
        required=False,
        help_text="Permanente: deixe o tempo vazio. Para duração definida, informe minutos inteiros.",
    )


class SlowForm(forms.Form):
    modo = forms.ChoiceField(label="Modo", choices=Transmissao.Modo.choices)
    tempo_slow_minutos = MinutosField(
        label="Duração do modo lento (minutos)",
        required=False,
        min_value=1,
        max_value=9223372036854775807,
        help_text="Vazio mantém o modo ativo sem fim programado. O intervalo entre mensagens é sempre 10 segundos.",
    )
