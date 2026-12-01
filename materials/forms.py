
from django import forms

from .models import Material


class MaterialForm(forms.ModelForm):

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        self.fields["subject"].choices = [
            ("", "Selecione a disciplina"),
            *Material.Subject.choices,
        ]

        self.fields["material_type"].choices = [
            ("", "Selecione o tipo"),
            *Material.MaterialType.choices,
        ]

    class Meta:
        model = Material

        fields = [
            "title",
            "subject",
            "material_type",
            "content",
        ]

        labels = {
            "title": "Título do material",
            "subject": "Disciplina",
            "material_type": "Tipo de material",
            "content": "Texto do material",
        }

        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-input",
                    "placeholder": "Ex.: Atividade de multiplicação",
                    "autocomplete": "off",
                }
            ),

            "subject": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),

            "material_type": forms.Select(
                attrs={
                    "class": "form-select",
                }
            ),

            "content": forms.Textarea(
                attrs={
                    "class": "form-textarea",
                    "rows": 16,
                    "placeholder": (
                        "Escreva ou cole o conteúdo "
                        "do seu material pedagógico..."
                    ),
                    "spellcheck": "true",
                }
            ),
        }


class MaterialFilterForm(forms.Form):

    q = forms.CharField(
        label="Pesquisar por título",
        required=False,
        max_length=200,
        widget=forms.TextInput(
            attrs={
                "class": "form-input",
                "type": "search",
                "placeholder": "Pesquisar material...",
                "autocomplete": "off",
            }
        ),
    )

    subject = forms.ChoiceField(
        label="Disciplina",
        required=False,
        choices=[
            ("", "Todas as disciplinas"),
            *Material.Subject.choices,
        ],
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )

    material_type = forms.ChoiceField(
        label="Tipo de material",
        required=False,
        choices=[
            ("", "Todos os tipos"),
            *Material.MaterialType.choices,
        ],
        widget=forms.Select(
            attrs={
                "class": "form-select",
            }
        ),
    )
