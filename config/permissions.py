from rest_framework.permissions import BasePermission


class IsChargeur(BasePermission):
    message = 'Réservé aux chargeurs disposant d’une entreprise chargeur.'

    def has_permission(self, request, view):
        user = request.user
        entreprise = getattr(user, 'entreprise', None)
        return bool(
            user.is_authenticated
            and user.role == 'chargeur'
            and entreprise
            and entreprise.type_entreprise == 'chargeur'
        )


class IsTransporteur(BasePermission):
    message = 'Réservé aux transporteurs disposant d’une entreprise transporteur.'

    def has_permission(self, request, view):
        user = request.user
        entreprise = getattr(user, 'entreprise', None)
        return bool(
            user.is_authenticated
            and user.role == 'transporteur'
            and entreprise
            and entreprise.type_entreprise == 'transporteur'
        )


class IsOwnerEntrepriseOrAdmin(BasePermission):
    message = "Vous n'êtes pas propriétaire de cette ressource."

    def has_object_permission(self, request, view, obj):
        user = request.user
        if not user.is_authenticated:
            return False
        if user.role == 'admin':
            return True

        owner_field = getattr(view, 'owner_field', 'entreprise')
        owner = getattr(obj, owner_field, None)
        entreprise = getattr(user, 'entreprise', None)
        return entreprise is not None and owner == entreprise
