from django.urls import path

from .views import (
    VehiculeCreateView,
    VehiculeDeleteView,
    VehiculeDetailView,
    VehiculeListView,
    VehiculeUpdateView,
)

app_name = 'vehicules'

urlpatterns = [
    path('', VehiculeListView.as_view(), name='list'),
    path('create/', VehiculeCreateView.as_view(), name='create'),
    path('<int:pk>/update/', VehiculeUpdateView.as_view(), name='update'),
    path('<int:pk>/delete/', VehiculeDeleteView.as_view(), name='delete'),
    path('<int:pk>/', VehiculeDetailView.as_view(), name='detail'),
]