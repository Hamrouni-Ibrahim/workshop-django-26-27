import copy

from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

from .models import Offre


class OffreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offre
        fields = '__all__'
        read_only_fields = (
            'transporteur',
            'statut',
            'date_proposition',
            'created_at',
            'updated_at',
        )

    def validate(self, attrs):
        request = self.context.get('request')
        entreprise = getattr(request.user, 'entreprise', None) if request else None
        vehicule = attrs.get(
            'vehicule',
            getattr(self.instance, 'vehicule', None),
        )
        if entreprise is None or entreprise.type_entreprise != 'transporteur':
            raise serializers.ValidationError(
                'Un transporteur avec une entreprise liée est requis.'
            )
        if vehicule is not None and vehicule.entreprise_id != entreprise.pk:
            raise serializers.ValidationError(
                {'vehicule': 'Le véhicule doit appartenir à votre entreprise.'}
            )

        candidate = copy.copy(self.instance) if self.instance else Offre()
        if self.instance is None:
            candidate.transporteur = entreprise
        for field, value in attrs.items():
            setattr(candidate, field, value)
        try:
            candidate.full_clean()
        except DjangoValidationError as error:
            detail = getattr(error, 'message_dict', error.messages)
            raise serializers.ValidationError(detail) from error
        return attrs
