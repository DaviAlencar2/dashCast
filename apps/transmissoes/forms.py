import re
from typing import ClassVar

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

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["limite_super_chats_nao_assinante"].required = False
        self.fields["limite_super_chats_assinante"].required = False

    class Meta:
        model = Transmissao
        fields = (
            "nome",
            "modo",
            "tempo_slow_minutos",
            "tipo",
            "limite_super_chats_nao_assinante",
            "limite_super_chats_assinante",
        )
        help_texts: ClassVar[dict[str, str]] = {
            "limite_super_chats_nao_assinante": (
                "Use 0 em um dos campos para desativar os Super Chats para aquele grupo."
            ),
        }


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
