from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from config.permissions import IsChargeur, IsOwnerEntrepriseOrAdmin
from OffresApp.serializers import OffreSerializer

from .models import Expedition
from .serializers import ExpeditionSerializer


class ExpeditionViewSet(viewsets.ModelViewSet):
    queryset = Expedition.objects.all()
    serializer_class = ExpeditionSerializer
    owner_field = 'entreprise'

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.role == 'admin':
            return queryset

        entreprise = getattr(user, 'entreprise', None)
        if user.role == 'chargeur':
            if entreprise is None:
                return queryset.none()
            return queryset.filter(entreprise=entreprise)
        if user.role == 'transporteur':
            return queryset.filter(statut='publiee')
        return queryset.none()

    def get_permissions(self):
        if self.action == 'create':
            permissions = [IsAuthenticated(), IsChargeur()]
        elif self.action in ('update', 'partial_update', 'destroy', 'offres'):
            permissions = [
                IsAuthenticated(),
                IsOwnerEntrepriseOrAdmin(),
            ]
        else:
            permissions = [IsAuthenticated()]
        return permissions

    def perform_create(self, serializer):
        serializer.save(entreprise=self.request.user.entreprise)

    @action(detail=True, methods=['get'])
    def offres(self, request, *args, **kwargs):
        expedition = self.get_object()
        offres = expedition.offres.select_related(
            'transporteur',
            'vehicule',
        ).order_by('-created_at')
        serializer = OffreSerializer(
            offres,
            many=True,
            context=self.get_serializer_context(),
        )
        return Response(serializer.data, status=status.HTTP_200_OK)
