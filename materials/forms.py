from django import forms

from .models import Material


class MaterialForm(forms.ModelForm):

    class Meta:
        model = Material

        fields = [
            "title",
            "subject",
            "material_type",
            "content",
        ]

        widgets = {
            "content": forms.Textarea(
                attrs={"rows": 10}
            ),
        }

class MaterialFilterForm(forms.Form):

    q = forms.CharField(
        label="Pesquisar por título",
        required=False,
        max_length=200,
        widget=forms.TextInput(
            attrs={"placeholder": "Digite o título..."}
        ),
    )

    subject = forms.ChoiceField(
        label="Disciplina",
        required=False,
        choices=[
            ("", "Todas as disciplinas"),
            *Material.Subject.choices,
        ],
    )

    material_type = forms.ChoiceField(
        label="Tipo de material",
        required=False,
        choices=[
            ("", "Todos os tipos"),
            *Material.MaterialType.choices,
        ],
    )