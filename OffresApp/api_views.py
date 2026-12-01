from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet

from config.permissions import IsOwnerEntrepriseOrAdmin, IsTransporteur

from .models import Offre
from .serializers import OffreSerializer


class OffreViewSet(ModelViewSet):
    queryset = Offre.objects.all()
    serializer_class = OffreSerializer
    owner_field = 'transporteur'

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

    def get_queryset(self):
        queryset = Offre.objects.select_related(
            'transporteur',
            'expedition',
            'vehicule',
        ).order_by('-created_at')
        user = self.request.user
        if user.role == 'admin':
            return queryset

        entreprise = getattr(user, 'entreprise', None)
        if entreprise is None:
            return queryset.none()
        if user.role == 'transporteur':
            return queryset.filter(transporteur=entreprise)
        if user.role == 'chargeur':
            return queryset.filter(expedition__entreprise=entreprise)
        return queryset.none()

    def perform_create(self, serializer):
        serializer.save(transporteur=self.request.user.entreprise)
