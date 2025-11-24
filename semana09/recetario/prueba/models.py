from django.db import models

# Create your models here.
class Notas(models.Model):
    id = models.AutoField(primary_key=True, null=False)
    nombre = models.TextField(null=False)

    class Meta:
        db_table = 'notas'
        verbose_name = 'Nota'
        verbose_name_plural = 'Notas'
