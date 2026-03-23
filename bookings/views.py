from django.shortcuts import render
from .models import Court # Import your database model
def sport_detail(request, sport_name):
    # Search the database for active courts that match the exact sport clicked
    specific_courts = Court.objects.filter(sport_type=sport_name, is_active=True)
    
    context = {
        'sport_name': sport_name,
        'courts': specific_courts
    }
    
    return render(request, 'sport_detail.html', context)
def home(request):
    # 1. Ask the database for all courts that are currently active
    available_courts = Court.objects.filter(is_active=True)
    
    # 2. Package them into a dictionary
    context = {
        'courts': available_courts
    }
    
    # 3. Send the package to the index.html page
    return render(request, 'index.html', context)