from django.db import models

# Create your models here.
class Offre(models.Model):
    prix = models.DecimalField(max_digits=10, decimal_places=2)
    delai_jours = models.PositiveIntegerField()
    statut = models.CharField(
        max_length=20,
        choices=[
            ('proposee', 'Proposée'),
            ('acceptee', 'Acceptée'),
            ('refusee', 'Refusée'),
            ('retiree', 'Retirée'),
        ],
        default='proposee',
    )
    date_proposition = models.DateField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    transporteur = models.ForeignKey('EntrepriseApp.Entreprise', on_delete=models.CASCADE, related_name='offres')
    expedition = models.ForeignKey('ExpeditionsApp.Expedition', on_delete=models.CASCADE, related_name='offres')
    vehicule = models.ForeignKey('VehiculesApp.Vehicule', on_delete=models.CASCADE, related_name='offres')

    def __str__(self):
        return f"Offre {self.id} - {self.expedition.reference} - {self.transporteur.raison_sociale}"
