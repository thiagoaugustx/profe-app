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