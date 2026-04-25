"""
URL configuration for Talaqi Transport Tracker core views.

This module defines all URL patterns for the web interface.
"""

from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    # Main pages
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('map/', views.map_view, name='map'),
    path('api-status/', views.api_status, name='api_status'),
    
    # Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    
    # Transport data
    path('routes/', views.routes, name='routes'),
    path('routes/<str:route_id>/', views.route_detail, name='route_detail'),
    path('stops/', views.stops, name='stops'),
    path('stops/<str:stop_id>/', views.stop_detail, name='stop_detail'),
    
    # User contributions
    path('crowd-reports/', views.crowd_reports, name='crowd_reports'),
    path('alerts/', views.alerts, name='alerts'),
    
    # AJAX endpoints
    path('submit-report/', views.submit_report, name='submit_report'),
]
