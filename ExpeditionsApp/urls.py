from django.urls import path

from . import views

app_name = 'expeditions'

urlpatterns = [
    path('', views.ExpeditionListView.as_view(), name='liste'),
    path('create/', views.ExpeditionCreateStartView.as_view(), name='create'),
    path(
        'create/<int:entreprise_id>/',
        views.ExpeditionCreateView.as_view(),
        name='create-for-company',
    ),
    path(
        '<str:reference>/update/',
        views.ExpeditionUpdateView.as_view(),
        name='update',
    ),
    path(
        '<str:reference>/delete/',
        views.ExpeditionDeleteView.as_view(),
        name='delete',
    ),
    path('<str:reference>/', views.ExpeditionDetailView.as_view(), name='detail'),
]