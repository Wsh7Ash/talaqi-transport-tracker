"""
API v1 URL configuration for Talaqi Transport Tracker.

This module defines all API endpoints for version 1 of the API.
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# Create router for API endpoints
router = DefaultRouter()
router.register(r'vehicles', views.VehiclePositionViewSet)
router.register(r'routes', views.RouteViewSet)
router.register(r'stops', views.StopViewSet)
router.register(r'trips', views.TripViewSet)
router.register(r'alerts', views.ServiceAlertViewSet)
router.register(r'reports', views.CrowdReportViewSet)
router.register(r'geofences', views.GeofenceViewSet)

urlpatterns = [
    # Router-based endpoints
    path('', include(router.urls)),
    
    # Direct endpoints
    path('vehicle-positions/', views.VehiclePositionList.as_view(), name='vehicle-positions'),
    path('nearby-stops/', views.NearbyStops.as_view(), name='nearby-stops'),
    path('route-info/<str:route_id>/', views.RouteInfo.as_view(), name='route-info'),
    path('trip-schedule/<str:trip_id>/', views.TripSchedule.as_view(), name='trip-schedule'),
    path('crowd-source/', views.CrowdSourceReport.as_view(), name='crowd-source'),
    path('system-status/', views.SystemStatus.as_view(), name='system-status'),
    path('health/', views.HealthCheck.as_view(), name='health-check'),
]
