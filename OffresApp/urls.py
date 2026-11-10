from django.urls import path

from . import views

app_name = 'offres'

urlpatterns = [
    path('', views.OffreListView.as_view(), name='liste'),
    path('ajouter/', views.OffreCreateStartView.as_view(), name='ajouter'),
    path(
        'ajouter/<int:entreprise_id>/',
        views.OffreCreateView.as_view(),
        name='ajouter-pour-transporteur',
    ),
    path('<int:pk>/update/', views.OffreUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', views.OffreDeleteView.as_view(), name='delete'),
    path('<int:pk>/', views.OffreDetailView.as_view(), name='detail'),
]
