from rest_framework import serializers

from .models import Entreprise


class EntrepriseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Entreprise
        fields = '__all__'
        read_only_fields = tuple(
            field.name for field in Entreprise._meta.fields
        )
