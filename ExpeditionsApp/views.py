from django.core.exceptions import ValidationError
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from EntrepriseApp.models import Entreprise
from .forms import ExpeditionForm
from .models import Expedition


def home(request):
    return HttpResponse("Welcome to the Expeditions page!")


def liste_expeditions(request):
    expeditions = (
        Expedition.objects
        .filter(statut='publiee')
        .select_related('entreprise')
        .order_by('-created_at')
    )
    return render(request, 'expeditions/liste.html', {'expeditions': expeditions})


def detail_expedition(request, reference):
    expedition = get_object_or_404(
        Expedition.objects.select_related('entreprise'),
        reference=reference,
    )
    offres = expedition.offres.select_related('transporteur', 'vehicule')
    return render(
        request,
        'expeditions/detail.html',
        {'expedition': expedition, 'offres': offres},
    )


class ExpeditionListView(ListView):
    model = Expedition
    template_name = 'expeditions/liste.html'
    context_object_name = 'expeditions'

    def get_queryset(self):
        return (
            Expedition.objects
            .filter(statut='publiee')
            .select_related('entreprise')
            .order_by('-created_at')
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['chargeurs'] = Entreprise.objects.filter(
            type_entreprise='chargeur',
        ).order_by('raison_sociale')
        return context


class ExpeditionDetailView(DetailView):
    model = Expedition
    template_name = 'expeditions/detail.html'
    context_object_name = 'expedition'
    slug_field = 'reference'
    slug_url_kwarg = 'reference'

    def get_queryset(self):
        return Expedition.objects.select_related('entreprise')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offres'] = self.object.offres.select_related(
            'transporteur',
            'vehicule',
        )
        return context


class ExpeditionCreateStartView(TemplateView):
    template_name = 'expeditions/select_chargeur.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['chargeurs'] = Entreprise.objects.filter(
            type_entreprise='chargeur',
        ).order_by('raison_sociale')
        return context


class ExpeditionCreateView(CreateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    success_url = reverse_lazy('expeditions:liste')

    def dispatch(self, request, *args, **kwargs):
        self.entreprise = get_object_or_404(
            Entreprise,
            pk=kwargs['entreprise_id'],
            type_entreprise='chargeur',
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.entreprise = self.entreprise
        try:
            return super().form_valid(form)
        except ValidationError as error:
            form.add_error(None, error.messages)
            return self.form_invalid(form)


class ExpeditionUpdateView(UpdateView):
    model = Expedition
    form_class = ExpeditionForm
    template_name = 'expeditions/form.html'
    success_url = reverse_lazy('expeditions:liste')
    slug_field = 'reference'
    slug_url_kwarg = 'reference'


class ExpeditionDeleteView(DeleteView):
    model = Expedition
    template_name = 'expeditions/confirm_delete.html'
    success_url = reverse_lazy('expeditions:liste')
    slug_field = 'reference'
    slug_url_kwarg = 'reference'