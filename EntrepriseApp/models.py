from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.core.validators import MinLengthValidator, RegexValidator

def generate_user_id():
    year_prefix = f"{timezone.now().year % 100:02d}user"
    existing_ids = Utilisateur.objects.filter(
        user_id__startswith=year_prefix
    ).values_list('user_id', flat=True)
    counters = [
        int(user_id[-2:])
        for user_id in existing_ids
        if user_id[-2:].isdigit()
    ]
    next_counter = max(counters, default=-1) + 1
    if next_counter > 99:
        raise ValueError('The yearly user ID counter has reached its limit.')
    return f"{year_prefix}{next_counter:02d}"


def email_validator(value):
    if not value:
        raise ValidationError("Le champ email ne peut pas être vide.")
    if not value.lower().endswith('@gmail.com'):
        raise ValidationError("Seuls les emails appartenant au domaine gmail.com sont acceptés.")


class Utilisateur(AbstractUser):
    user_id = models.CharField(max_length=8, default=generate_user_id, editable=False, primary_key=True)
    email = models.EmailField(unique=True,validators=[email_validator])
    role = models.CharField(
        max_length=20,
        choices=[('chargeur', 'Chargeur'), ('transporteur', 'Transporteur'), ('admin', 'Administrateur')],
        default='chargeur',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    telephone = models.CharField(max_length=8)
    REQUIRED_FIELDS = ['email','telephone']
    def __str__(self):
        return self.username


class Entreprise(models.Model):
    raison_sociale = models.CharField(max_length=100)
    matricule_fiscale = models.CharField(
        max_length=17,
        unique=True,
        validators=[RegexValidator(r'^\d{7}[/ -]?[A-Za-z][/ -]?[ABDNPEabdnpe][/ -]?[MPCNEmpcne][/ -]?\d{3}$')],
    )
    type_entreprise = models.CharField(max_length=20, choices=[('chargeur', 'chargeur'), ('transporteur', 'transporteur')])
    adresse = models.TextField(validators=[MinLengthValidator(20, 'Une adresse doit contenir au moins 20 caractères')])
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)
    def __str__(self):
        return self.raison_sociale