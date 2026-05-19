from django.db import models

class Formation(models.Model):
    titre = models.CharField(max_length=100)
    duree = models.IntegerField(help_text="Durée en heures")
    prix = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self):
        return self.titre