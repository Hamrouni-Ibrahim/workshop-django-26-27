"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView
from .view import home, homewithName
from EntrepriseApp.views import InscriptionView

from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from EntrepriseApp.api_views import EntrepriseViewSet
from ExpeditionsApp.views_api import ExpeditionViewSet
from OffresApp.api_views import OffreViewSet
from VehiculesApp.api_views import VehiculeViewSet

api_router = DefaultRouter()
api_router.register('expeditions', ExpeditionViewSet, basename='expedition')
api_router.register('offres', OffreViewSet, basename='offre')
api_router.register('vehicules', VehiculeViewSet, basename='vehicule')
api_router.register('entreprises', EntrepriseViewSet, basename='entreprise')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(api_router.urls)),
    path('api-auth/', include('rest_framework.urls')),
    path('api/auth/token/', obtain_auth_token, name='api-token-auth'),
    path(
        'api/auth/jwt/',
        TokenObtainPairView.as_view(),
        name='api-token-obtain-pair',
    ),
    path(
        'api/auth/jwt/refresh/',
        TokenRefreshView.as_view(),
        name='api-token-refresh',
    ),
    path('', home, name='home'),
    path('comptes/', include('django.contrib.auth.urls')),
    path('comptes/inscription/', InscriptionView.as_view(), name='inscription'),
    path('entreprises/', include('EntrepriseApp.urls')),
    path('expeditions/', include('ExpeditionsApp.urls')),
    path('vehicules/', include('VehiculesApp.urls')),
    path('offres/', include('OffresApp.urls')),
    path('vehciules/create/', RedirectView.as_view(url='/vehicules/create/')),
    path('vehicule/update', RedirectView.as_view(url='/vehicules/'), name='vehicle-update-selector'),
    path('vehicule/update/', RedirectView.as_view(url='/vehicules/')),
    path('<str:nom>/', homewithName, name='home-with-name'),
]
