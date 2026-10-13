from django.contrib import admin
from django.db import transaction
from django.utils.html import format_html
from django.utils import timezone

from OffresApp.models import Offre
from .models import Expedition


class EnRetardFilter(admin.SimpleListFilter):
	title = 'en retard'
	parameter_name = 'en_retard'

	def lookups(self, request, model_admin):
		return (('oui', 'Oui'), ('non', 'Non'))

	def queryset(self, request, queryset):
		overdue = {'statut': 'publiee', 'date_souhaitee__lt': timezone.now().date()}
		if self.value() == 'oui':
			return queryset.filter(**overdue)
		if self.value() == 'non':
			return queryset.exclude(**overdue)
		return queryset


class OffreInline(admin.StackedInline):
	model = Offre
	extra = 0
	fk_name = 'expedition'
	readonly_fields = ('transporteur', 'vehicule', 'prix', 'delai_jours', 'statut')
	show_change_link = True
	can_delete = False


@admin.action(description='Clôturer les expéditions sélectionnées')
def cloturer_expeditions(modeladmin, request, queryset):
	count = 0
	with transaction.atomic():
		for expedition in queryset.filter(statut='en_cours'):
			expedition.statut = 'livree'
			expedition.full_clean()
			expedition.save()
			count += 1
	modeladmin.message_user(request, f'{count} expédition(s) clôturée(s).')


@admin.display(description='Statut')
def statut_colore(self, obj):
	colors = {
		'publiee': '#337ab7',
		'attribuee': '#f0ad4e',
		'en_cours': '#5bc0de',
		'livree': '#5cb85c',
		'annulee': '#d9534f',
	}
	return format_html(
		'<span style="color:white;background:{};padding:3px 8px;border-radius:4px;">{}</span>',
		colors.get(obj.statut, '#777'),
		obj.get_statut_display(),
	)


@admin.register(Expedition)
class ExpeditionAdmin(admin.ModelAdmin):
	list_display = ('reference', 'entreprise', 'ville_depart', 'ville_arrivee', 'statut_colore', 'date_souhaitee')
	list_filter = ('statut', 'ville_depart', EnRetardFilter)
	search_fields = ('reference', 'entreprise__raison_sociale')
	list_editable = ('date_souhaitee',)
	ordering = ('-created_at',)
	date_hierarchy = 'date_souhaitee'
	list_per_page = 25
	autocomplete_fields = ('entreprise',)
	readonly_fields = ('reference', 'created_at', 'updated_at', 'statut_colore')
	actions = (cloturer_expeditions,)
	inlines = [OffreInline]
	fieldsets = (
		('Trajet', {'fields': ('reference', 'entreprise', 'ville_depart', 'ville_arrivee')}),
		('Marchandise', {'fields': ('poids_kg', 'description', 'date_souhaitee')}),
		('Suivi', {'fields': ('statut', 'statut_colore', 'created_at', 'updated_at')}),
	)
	statut_colore = statut_colore


