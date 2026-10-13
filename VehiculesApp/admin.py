from django.contrib import admin

from .models import Vehicule


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
	list_display = ('immatriculation', 'type_vehicule', 'capacite_kg', 'entreprise', 'disponible', 'created_at')
	list_filter = ('type_vehicule', 'disponible', 'entreprise__type_entreprise')
	search_fields = ('immatriculation', 'entreprise__raison_sociale')
	list_editable = ('disponible',)
	ordering = ('-created_at',)
	date_hierarchy = 'created_at'
	list_per_page = 25
	autocomplete_fields = ('entreprise',)
	readonly_fields = ('created_at', 'updated_at')
	fieldsets = (
		('Identification', {'fields': ('immatriculation', 'type_vehicule')}),
		('Exploitation', {'fields': ('capacite_kg', 'disponible', 'entreprise')}),
		('Dates', {'fields': ('created_at', 'updated_at')}),
	)
