from django.core.exceptions import ValidationError
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.urls import reverse, reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from EntrepriseApp.models import Entreprise
from ExpeditionsApp.models import Expedition
from VehiculesApp.models import Vehicule
from .forms import OffreForm
from .models import Offre


class OffreListView(ListView):
    model = Offre
    template_name = 'offres/liste.html'
    context_object_name = 'offres'

    def get_queryset(self):
        return Offre.objects.select_related(
            'expedition',
            'transporteur',
            'vehicule',
        ).order_by('-created_at')


class OffreDetailView(DetailView):
    model = Offre
    template_name = 'offres/detail.html'
    context_object_name = 'offre'

    def get_queryset(self):
        return Offre.objects.select_related(
            'expedition',
            'transporteur',
            'vehicule',
        )


class OffreCreateStartView(TemplateView):
    template_name = 'offres/select_transporteur.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transporteurs'] = Entreprise.objects.filter(
            type_entreprise='transporteur',
        ).order_by('raison_sociale')
        return context


class OffreCreateView(CreateView):
    model = Offre
    form_class = OffreForm
    template_name = 'offres/form.html'

    def dispatch(self, request, *args, **kwargs):
        self.transporteur = get_object_or_404(
            Entreprise,
            pk=kwargs['entreprise_id'],
            type_entreprise='transporteur',
        )
        return super().dispatch(request, *args, **kwargs)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['expedition'].queryset = Expedition.objects.filter(
            statut='publiee',
        )
        form.fields['vehicule'].queryset = Vehicule.objects.filter(
            entreprise=self.transporteur,
            disponible=True,
        )
        return form

    def form_valid(self, form):
        form.instance.transporteur = self.transporteur
        try:
            return super().form_valid(form)
        except ValidationError as error:
            form.add_error(None, error.messages)
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse(
            'expeditions:detail',
            kwargs={'reference': self.object.expedition.reference},
        )


class OffreUpdateView(UpdateView):
    model = Offre
    form_class = OffreForm
    template_name = 'offres/form.html'

    def get_queryset(self):
        return Offre.objects.filter(statut='proposee').select_related(
            'transporteur',
            'vehicule',
        )

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['expedition'].queryset = Expedition.objects.filter(
            statut='publiee',
        )
        form.fields['vehicule'].queryset = Vehicule.objects.filter(
            entreprise=self.object.transporteur,
        ).filter(
            Q(disponible=True) | Q(pk=self.object.vehicule_id),
        )
        return form

    def form_valid(self, form):
        form.instance.transporteur = self.object.transporteur
        try:
            return super().form_valid(form)
        except ValidationError as error:
            form.add_error(None, error.messages)
            return self.form_invalid(form)

    def get_success_url(self):
        return reverse(
            'expeditions:detail',
            kwargs={'reference': self.object.expedition.reference},
        )


class OffreDeleteView(DeleteView):
    model = Offre
    template_name = 'offres/confirm_delete.html'
    success_url = reverse_lazy('offres:liste')

    def get_queryset(self):
        return Offre.objects.filter(statut='proposee')
