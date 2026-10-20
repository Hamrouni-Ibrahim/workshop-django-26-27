from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import UserCreationForm

from .models import Entreprise, Utilisateur
from VehiculesApp.models import Vehicule

admin.site_header = 'TransConnect Administration'
admin.site.site_title = 'TransConnect Admin'
admin.site.index_title = 'tableau de bord'
    




class UtilisateurCreationForm(UserCreationForm):
    class Meta:
        model = Utilisateur
        fields = ('username', 'email', 'telephone', 'role')


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    add_form = UtilisateurCreationForm
    list_display = ('user_id', 'username', 'email', 'role', 'telephone', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('user_id', 'username', 'email', 'telephone')
    list_editable = ('role',)
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 25
    readonly_fields = ('user_id', 'created_at', 'updated_at', 'last_login', 'date_joined')
    fieldsets = (
        ('Compte', {'fields': ('user_id', 'username', 'password')}),
        ('Informations personnelles', {'fields': ('first_name', 'last_name', 'email', 'telephone')}),
        ('Rôle et accès', {'fields': ('role', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('last_login', 'date_joined', 'created_at', 'updated_at')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('username', 'email', 'telephone', 'role', 'password1', 'password2'),
        }),
    )


class VehiculeInline(admin.TabularInline):
    model = Vehicule
    extra = 0
    fields = ('immatriculation', 'type_vehicule', 'capacite_kg', 'disponible')


@admin.register(Entreprise)
class EntrepriseAdmin(admin.ModelAdmin):
    list_display = ('raison_sociale', 'matricule_fiscale', 'type_entreprise', 'utilisateur', 'created_at')
    list_filter = ('type_entreprise',)
    search_fields = ('raison_sociale', 'matricule_fiscale', 'utilisateur__username', 'utilisateur__email')
    list_editable = ('type_entreprise',)
    ordering = ('-created_at',)
    date_hierarchy = 'created_at'
    list_per_page = 25
    autocomplete_fields = ('utilisateur',)
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Identité', {'fields': ('raison_sociale', 'matricule_fiscale', 'type_entreprise')}),
        ('Contact', {'fields': ('adresse', 'utilisateur')}),
        ('Dates', {'fields': ('created_at', 'updated_at')}),
    )
    inlines = [VehiculeInline]


admin.site.site_header = 'TransConnect Administration'
admin.site.site_title = 'TransConnect Admin'
admin.site.index_title = 'Pilotage TransConnect'

