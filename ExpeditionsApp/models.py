from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone


def generate_reference():
    year_prefix = f'EXP-{timezone.now().year % 100:02d}-'
    existing_references = Expedition.objects.filter(
        reference__startswith=year_prefix
    ).values_list('reference', flat=True)
    counters = [
        int(reference[-5:])
        for reference in existing_references
        if reference[-5:].isdigit()
    ]
    next_counter = max(counters, default=0) + 1
    if next_counter > 99999:
        raise ValueError('The yearly expedition counter has reached its limit.')
    return f'{year_prefix}{next_counter:05d}'

# Create your models here.
class Expedition(models.Model):
    reference = models.CharField(
        max_length=12,
        unique=True,
        default=generate_reference,
        validators=[RegexValidator(r'^EXP-\d{2}-\d{5}$')],
    )
    ville_depart = models.CharField(max_length=100)
    ville_arrivee = models.CharField(max_length=100)
    date_souhaitee = models.DateField()
    poids_kg = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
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

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def clean(self):
        super().clean()
        if self.entreprise_id and self.entreprise.type_entreprise != 'chargeur':
            raise ValidationError({'entreprise': 'Une expédition doit appartenir à une entreprise chargeur.'})

