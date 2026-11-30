
from django import forms
from django.contrib.auth.forms import AuthenticationForm


class LoginForm(AuthenticationForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["username"].label = "E-mail"

        self.fields["username"].widget = forms.EmailInput(
            attrs={
                **self.fields["username"].widget.attrs,
                "class": "form-input",
                "placeholder": "Seu endereço de e-mail",
                "autocomplete": "username",
                "autocapitalize": "none",
                "spellcheck": "false",
            }
        )

        self.fields["password"].label = "Senha"

        self.fields["password"].widget.attrs.update(
            {
                "class": "form-input",
                "placeholder": "Digite sua senha",
                "autocomplete": "current-password",
            }
        )
