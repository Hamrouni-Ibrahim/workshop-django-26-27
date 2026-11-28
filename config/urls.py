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

urlpatterns = [
    path('admin/', admin.site.urls),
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
