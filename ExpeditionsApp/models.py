from django.db import models
import uuid


def generate_reference():
    return f'EXP-{uuid.uuid4().hex[:12].upper()}'

# Create your models here.
class Expedition(models.Model):
    reference = models.CharField(max_length=20, unique=True, default=generate_reference)
    ville_depart = models.CharField(max_length=100)
    ville_arrivee = models.CharField(max_length=100)
    date_souhaitee = models.DateField()
    poids_kg = models.DecimalField(max_digits=10, decimal_places=2)
    description = models.TextField()
    statut = models.CharField(
        max_length=20,
        choices=[
            ('publiee', 'Publiée'),
            ('attribuee', 'Attribuée'),
            ('en_cours', 'En cours'),
            ('livree', 'Livrée'),
            ('annulee', 'Annulée'),
        ],
        default='publiee',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    entreprise = models.ForeignKey('EntrepriseApp.Entreprise', on_delete=models.CASCADE, related_name='expeditions')

    def __str__(self):
        return self.reference 