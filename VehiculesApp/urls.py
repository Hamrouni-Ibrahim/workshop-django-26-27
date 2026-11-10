from django.urls import path

from .views import (
    VehiculeCreateStartView,
    VehiculeCreateView,
    VehiculeDeleteView,
    VehiculeDetailView,
    VehiculeListView,
    VehiculeUpdateView,
)

app_name = 'vehicules'

urlpatterns = [
    path('', VehiculeListView.as_view(), name='list'),
    path('create/', VehiculeCreateStartView.as_view(), name='create'),
    path(
        'create/<int:entreprise_id>/',
        VehiculeCreateView.as_view(),
        name='create-for-company',
    ),
    path('<int:pk>/update/', VehiculeUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', VehiculeDeleteView.as_view(), name='delete'),
    path('<int:pk>/', VehiculeDetailView.as_view(), name='detail'),
]