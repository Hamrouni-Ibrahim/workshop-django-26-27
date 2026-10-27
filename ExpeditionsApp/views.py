from django.http import HttpResponse
from django.shortcuts import get_object_or_404, render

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