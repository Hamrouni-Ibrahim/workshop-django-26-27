from django.http import HttpResponse

def home(request):
    return HttpResponse("Welcome to the home page!")


def homewithName(request, nom):
    return HttpResponse(f"Welcome, {nom}!")