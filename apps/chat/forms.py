from django import forms


class MensagemForm(forms.Form):
    texto = forms.CharField(
        label="Mensagem",
        widget=forms.Textarea(attrs={"rows": 2}),
        error_messages={"required": "Escreva uma mensagem."},
    )
