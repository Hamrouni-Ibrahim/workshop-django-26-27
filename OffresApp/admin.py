import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils.html import format_html

from .models import Offre


@admin.action(description='Exporter la sélection en CSV')
def exporter_offres_csv(modeladmin, request, queryset):
	response = HttpResponse(content_type='text/csv')
	response['Content-Disposition'] = 'attachment; filename="offres.csv"'
	writer = csv.writer(response)
	writer.writerow(['reference_expedition', 'transporteur', 'prix', 'statut'])
	for offre in queryset.select_related('expedition', 'transporteur'):
		writer.writerow([
			offre.expedition.reference,
			offre.transporteur.raison_sociale,
			offre.prix,
			offre.statut,
		])
	return response


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
	list_display = ('id', 'expedition', 'transporteur', 'prix', 'delai_jours', 'statut_colore', 'date_proposition')
	list_filter = ('statut', 'transporteur')
	search_fields = ('expedition__reference', 'transporteur__raison_sociale', 'vehicule__immatriculation')
	list_editable = ('prix', 'delai_jours')
	ordering = ('-created_at',)
	date_hierarchy = 'date_proposition'
	list_per_page = 25
	autocomplete_fields = ('expedition', 'transporteur', 'vehicule')
	readonly_fields = ('date_proposition', 'created_at', 'updated_at', 'statut_colore')
	actions = (exporter_offres_csv,)
	fieldsets = (
		("Détails de l'offre", {'fields': ('expedition', 'transporteur', 'vehicule')}),
		('Conditions', {'fields': ('prix', 'delai_jours')}),
		('Suivi', {'fields': ('statut', 'statut_colore', 'date_proposition', 'created_at', 'updated_at')}),
	)

	def get_readonly_fields(self, request, obj=None):
		fields = list(super().get_readonly_fields(request, obj))
		if obj and obj.statut == 'acceptee':
			fields.extend(('prix', 'delai_jours'))
		return tuple(dict.fromkeys(fields))

	@admin.display(description='Statut')
	def statut_colore(self, obj):
		colors = {
			'proposee': '#f0ad4e',
			'acceptee': '#5cb85c',
			'refusee': '#d9534f',
			'retiree': '#777',
		}
		return format_html(
			'<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
			colors.get(obj.statut, '#999'),
			obj.get_statut_display(),
		)


