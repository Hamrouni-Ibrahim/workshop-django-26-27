from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from config.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur

from .models import Vehicule
from .serializers import VehiculeSerializer


class VehiculeViewSet(ModelViewSet):
    queryset = Vehicule.objects.all()
    serializer_class = VehiculeSerializer
    owner_field = 'entreprise'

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
            return queryset.filter(entreprise=entreprise)
        if (
            user.role == 'chargeur'
            and entreprise.type_entreprise == 'chargeur'
        ):
            return queryset.filter(
                offres__expedition__entreprise=entreprise,
            ).distinct()
        return queryset.none()

    def get_permissions(self):
        if self.action == 'create':
            permissions = [IsAuthenticated(), IsTransporteur()]
        elif self.action in ('update', 'partial_update', 'destroy'):
            permissions = [
                IsAuthenticated(),
                IsOwnerEntrepriseOrAdmin(),
            ]
        else:
            permissions = [IsAuthenticated()]
        return permissions

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)
