from django.db.models import Q
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ReadOnlyModelViewSet

from OffresApp.models import Offre

from .models import Entreprise
from .serializers import EntrepriseSerializer


class EntrepriseViewSet(ReadOnlyModelViewSet):
    queryset = Entreprise.objects.all().order_by('raison_sociale')
    serializer_class = EntrepriseSerializer
    permission_classes = (IsAuthenticated,)

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.role == 'admin':
            return queryset

        entreprise = getattr(user, 'entreprise', None)
        if entreprise is None:
            return queryset.none()
        if (
            user.role == 'transporteur'
            and entreprise.type_entreprise == 'transporteur'
        ):
            return queryset.filter(pk=entreprise.pk)
        if (
            user.role == 'chargeur'
            and entreprise.type_entreprise == 'chargeur'
        ):
            carrier_ids = Offre.objects.filter(
                expedition__entreprise=entreprise,
            ).values('transporteur_id')
            return queryset.filter(
                Q(pk=entreprise.pk) | Q(pk__in=carrier_ids),
            ).distinct()
        return queryset.none()
