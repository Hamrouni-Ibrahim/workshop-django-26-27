from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.utils import timezone


class Offre(models.Model):
    prix = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    delai_jours = models.PositiveIntegerField(validators=[MinValueValidator(1)])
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

    def clean(self):
        super().clean()
        errors = {}

        if self.transporteur_id and self.transporteur.type_entreprise != 'transporteur':
            errors['transporteur'] = 'Une offre doit être proposée par une entreprise transporteur.'

        if self.vehicule_id and self.transporteur_id:
            if self.vehicule.entreprise_id != self.transporteur_id:
                errors['vehicule'] = 'Le véhicule doit appartenir au transporteur de l’offre.'
            if not self.vehicule.disponible and not self.pk:
                errors['vehicule'] = 'Un véhicule indisponible ne peut pas être proposé.'

        if self.expedition_id:
            if self._state.adding and self.expedition.statut != 'publiee':
                errors['expedition'] = 'Une expédition doit être publiée pour recevoir une offre.'
            if self.statut == 'acceptee' and self.expedition.statut != 'publiee':
                old_status = Offre.objects.filter(pk=self.pk).values_list('statut', flat=True).first()
                if old_status != 'acceptee':
                    errors['statut'] = 'Seule une expédition publiée peut recevoir une offre acceptée.'

        if self.statut == 'proposee' and self.transporteur_id and self.expedition_id:
            duplicate = Offre.objects.filter(
                transporteur_id=self.transporteur_id,
                expedition_id=self.expedition_id,
                statut='proposee',
            ).exclude(pk=self.pk)
            if duplicate.exists():
                errors['transporteur'] = 'Ce transporteur a déjà une offre proposée sur cette expédition.'

        if self.vehicule_id and self.expedition_id:
            weight = self.expedition.poids_kg
            limits = {
                'camionnette': (Decimal('0'), Decimal('1500')),
                'fourgon': (Decimal('0'), Decimal('3500')),
                'camion_porteur': (Decimal('3500'), Decimal('19000')),
                'semi_remorque': (Decimal('19000'), Decimal('26000')),
            }
            minimum, maximum = limits[self.vehicule.type_vehicule]
            if weight < minimum or weight > maximum:
                errors['vehicule'] = 'Le véhicule est incompatible avec le poids de l’expédition.'

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        old_status = None
        if self.pk:
            old_status = Offre.objects.filter(pk=self.pk).values_list('statut', flat=True).first()

        self.full_clean()
        with transaction.atomic():
            super().save(*args, **kwargs)
            if self.statut == 'acceptee' and old_status != 'acceptee':
                now = timezone.now()
                self.expedition.__class__.objects.filter(pk=self.expedition_id).update(
                    statut='attribuee',
                    updated_at=now,
                )
                Offre.objects.filter(
                    expedition_id=self.expedition_id,
                    statut='proposee',
                ).exclude(pk=self.pk).update(statut='refusee', updated_at=now)
        
