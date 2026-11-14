from django.shortcuts import render

def home(request):
    return render(request, 'home.html')


def homewithName(request, nom):
    return render(request, 'home.html', {'name': nom})