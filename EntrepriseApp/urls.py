from django.urls import path

from .views import EntrepriseCreateView

app_name = 'entreprises'

urlpatterns = [
    path('ajouter/', EntrepriseCreateView.as_view(), name='ajouter'),
]
