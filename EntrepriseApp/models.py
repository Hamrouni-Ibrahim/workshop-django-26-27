from django.db import models
from django.contrib.auth.models import AbstractUser
import uuid


def generate_user_id():
    return uuid.uuid4().hex[:8].upper()

# Create your models here.
class Utilisateur(AbstractUser):
    user_id = models.CharField(max_length=8, default=generate_user_id, editable=False, primary_key=True)
    email = models.EmailField(unique=True)
    role = models.CharField(
        max_length=20,
        choices=[('chargeur', 'Chargeur'), ('transporteur', 'Transporteur'), ('admin', 'Administrateur')],
        default='chargeur',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    telephone = models.CharField(max_length=8)
    def __str__(self):
        return self.username


class Entreprise(models.Model):
    raison_sociale = models.CharField(max_length=100)
    matricule_fiscale = models.CharField(max_length=17, unique=True)
    type_entreprise = models.CharField(max_length=20, choices=[('chargeur', 'chargeur'), ('transporteur', 'transporteur')])
    adresse = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    utilisateur = models.OneToOneField(Utilisateur, on_delete=models.CASCADE)
    def __str__(self):
        return self.raison_sociale