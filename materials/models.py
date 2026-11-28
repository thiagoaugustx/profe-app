from django.conf import settings
from django.db import models


class Material(models.Model):

    class Subject(models.TextChoices):
        PORTUGUESE = "portuguese", "Língua Portuguesa"
        MATHEMATICS = "mathematics", "Matemática"
        HISTORY = "history", "História"
        GEOGRAPHY = "geography", "Geografia"
        SCIENCE = "science", "Ciências"
        ARTS = "arts", "Artes"
        WRITING = "writing", "Produção Textual"

    class MaterialType(models.TextChoices):
        ACTIVITY = "activity", "Atividade em folha"
        EXAM = "exam", "Prova regular"
        ASSESSMENT = "assessment", "Atividade avaliativa"
        ADAPTED = "adapted", "Avaliação adaptada"

    owner = models.ForeignKey(
    settings.AUTH_USER_MODEL,
    on_delete=models.PROTECT,
    related_name="materials",
    verbose_name="Proprietário",
    )

    title = models.CharField(
        max_length=200,
        verbose_name="Título",
    )

    subject = models.CharField(
        max_length=30,
        choices=Subject.choices,
        verbose_name="Disciplina",
    )

    material_type = models.CharField(
        max_length=30,
        choices=MaterialType.choices,
        verbose_name="Tipo de material",
    )

    content = models.TextField(
        verbose_name="Conteúdo",
    )

    created_at = models.DateTimeField(
    auto_now_add=True,
    verbose_name="Criado em",
    )

    updated_at = models.DateTimeField(
    auto_now=True,
    verbose_name="Atualizado em",
    )

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "Material pedagógico"
        verbose_name_plural = "Materiais pedagógicos"

    def __str__(self):
        return self.title