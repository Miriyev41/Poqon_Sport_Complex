"""
URL configuration for sports_facility project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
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
from django.urls import path, include
from bookings import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.home, name='home'),

    # NEW: Our custom signup route
    path('accounts/signup/', views.signup, name='signup'),

    # Django's built-in auth routes (login, logout, etc.)
    path('accounts/', include('django.contrib.auth.urls')),

    path('search/', views.search_courts, name='search_courts'),
    path('sport/<str:sport_name>/', views.sport_detail, name='sport_detail'),
    path('court/<int:court_id>/', views.court_calendar, name='court_calendar'),
    path('court/<int:court_id>/times/', views.time_slots, name='time_slots'),
    path('book/confirm/', views.confirm_booking, name='confirm_booking'),
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('manager/', views.manager_dashboard, name='manager_dashboard'),
]