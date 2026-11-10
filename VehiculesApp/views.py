from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from EntrepriseApp.models import Entreprise
from .forms import VehiculeForm
from .models import Vehicule


# Create your views here.


class VehiculeListView(ListView):
    model = Vehicule
    template_name = 'vehicules/list.html'
    context_object_name = 'vehicules'

    def get_queryset(self):
        return Vehicule.objects.select_related('entreprise').order_by(
            '-created_at',
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transporteurs'] = Entreprise.objects.filter(
            type_entreprise='transporteur',
        ).order_by('raison_sociale')
        return context


class VehiculeDetailView(DetailView):
    model = Vehicule
    template_name = 'vehicules/detail.html'
    context_object_name = 'vehicule'

    def get_queryset(self):
        return Vehicule.objects.select_related('entreprise')


class VehiculeCreateStartView(TemplateView):
    template_name = 'vehicules/select_entreprise.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['transporteurs'] = Entreprise.objects.filter(
            type_entreprise='transporteur',
        ).order_by('raison_sociale')
        return context


class VehiculeCreateView(CreateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:list')

    def dispatch(self, request, *args, **kwargs):
        self.entreprise = get_object_or_404(
            Entreprise,
            pk=kwargs['entreprise_id'],
            type_entreprise='transporteur',
        )
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.entreprise = self.entreprise
        try:
            return super().form_valid(form)
        except ValidationError as error:
            form.add_error(None, error.messages)
            return self.form_invalid(form)


class VehiculeUpdateView(UpdateView):
    model = Vehicule
    form_class = VehiculeForm
    template_name = 'vehicules/form.html'
    success_url = reverse_lazy('vehicules:list')


class VehiculeDeleteView(DeleteView):
    model = Vehicule
    template_name = 'vehicules/confirm_delete.html'
    success_url = reverse_lazy('vehicules:list')
