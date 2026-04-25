"""
API v1 views for Talaqi Transport Tracker.

This module contains all API endpoints for the GTFS-Flex
public transport monitoring system.
"""

from django.shortcuts import get_object_or_404
from django.contrib.gis.geos import Point
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import Distance as DistanceMeasure
from django.db.models import Q
from django.utils import timezone
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination

from models.database import (
    VehiclePosition, Route, Stop, Trip, ServiceAlert,
    CrowdReport, Geofence, SystemStatus
)
from .serializers import (
    VehiclePositionSerializer, RouteSerializer, StopSerializer,
    TripSerializer, ServiceAlertSerializer, CrowdReportSerializer,
    GeofenceSerializer, SystemStatusSerializer
)


class VehiclePositionViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for vehicle positions."""
    queryset = VehiclePosition.objects.all()
    serializer_class = VehiclePositionSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['route', 'current_status', 'direction_id']
    
    def get_queryset(self):
        queryset = super().get_queryset()
        # Filter by recent positions (last 10 minutes)
        ten_minutes_ago = timezone.now() - timezone.timedelta(minutes=10)
        return queryset.filter(timestamp__gte=ten_minutes_ago)


class RouteViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for route information."""
    queryset = Route.objects.select_related('agency').all()
    serializer_class = RouteSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['agency', 'route_type', 'continuous_pickup']


class StopViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for stop information."""
    queryset = Stop.objects.all()
    serializer_class = StopSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['zone_id', 'location_type', 'stop_area_id']


class TripViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for trip information."""
    queryset = Trip.objects.select_related('route').all()
    serializer_class = TripSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['route', 'service_id', 'direction_id']


class ServiceAlertViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for service alerts."""
    queryset = ServiceAlert.objects.filter(is_active=True).select_related('agency', 'route', 'stop')
    serializer_class = ServiceAlertSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['agency', 'route', 'stop', 'severity']


class CrowdReportViewSet(viewsets.ModelViewSet):
    """API endpoint for crowd reports."""
    queryset = CrowdReport.objects.select_related('user').all()
    serializer_class = CrowdReportSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filterset_fields = ['report_type', 'is_verified', 'user']
    
    def perform_create(self, serializer):
        # Set the user from request
        serializer.save(user=self.request.user)


class GeofenceViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for geofence information."""
    queryset = Geofence.objects.filter(is_active=True).all()
    serializer_class = GeofenceSerializer
    permission_classes = [permissions.AllowAny]
    filterset_fields = ['geofence_type']


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def VehiclePositionList(request):
    """Get all current vehicle positions."""
    positions = VehiclePosition.objects.filter(
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=5)
    ).select_related('route', 'trip')
    
    serializer = VehiclePositionSerializer(positions, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def NearbyStops(request):
    """Find stops near a given location."""
    lat = request.query_params.get('lat')
    lon = request.query_params.get('lon')
    radius = float(request.query_params.get('radius', 1000))  # Default 1km
    
    if not lat or not lon:
        return Response(
            {'error': 'Latitude and longitude are required'},
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Create point from coordinates
    user_location = Point(float(lon), float(lat), srid=4326)
    
    # Find nearby stops
    nearby_stops = Stop.objects.annotate(
        distance=Distance('location', user_location)
    ).filter(distance__lte=radius).order_by('distance')
    
    serializer = StopSerializer(nearby_stops, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def RouteInfo(request, route_id):
    """Get detailed information about a specific route."""
    route = get_object_or_404(Route, route_id=route_id)
    serializer = RouteSerializer(route)
    
    # Get current vehicle positions for this route
    current_positions = VehiclePosition.objects.filter(
        route=route,
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=5)
    ).select_related('trip')
    
    position_serializer = VehiclePositionSerializer(current_positions, many=True)
    
    return Response({
        'route': serializer.data,
        'current_positions': position_serializer.data,
        'last_updated': timezone.now()
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def TripSchedule(request, trip_id):
    """Get schedule information for a specific trip."""
    trip = get_object_or_404(Trip, trip_id=trip_id)
    serializer = TripSerializer(trip)
    
    # Get stop times for this trip
    stop_times = trip.stop_times.select_related('stop').order_by('stop_sequence')
    
    # You would need to create StopTimeSerializer
    from .serializers import StopTimeSerializer
    stop_times_serializer = StopTimeSerializer(stop_times, many=True)
    
    return Response({
        'trip': serializer.data,
        'schedule': stop_times_serializer.data
    })


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def CrowdSourceReport(request):
    """Submit a crowd-sourced report."""
    serializer = CrowdReportSerializer(data=request.data)
    
    if serializer.is_valid():
        # Set the user from request
        serializer.save(user=request.user)
        
        return Response({
            'success': True,
            'message': 'Report submitted successfully',
            'report_id': serializer.data['id']
        }, status=status.HTTP_201_CREATED)
    else:
        return Response({
            'success': False,
            'errors': serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def SystemStatus(request):
    """Get overall system status."""
    # Get latest status for each component
    latest_statuses = {}
    
    for component_choice, _ in SystemStatus._meta.get_field('component').choices:
        latest = SystemStatus.objects.filter(
            component=component_choice
        ).order_by('-last_check').first()
        
        if latest:
            latest_statuses[component_choice] = SystemStatusSerializer(latest).data
    
    # Calculate overall system health
    all_healthy = all(
        status.get('status') == 'healthy' 
        for status in latest_statuses.values()
    )
    
    overall_status = 'healthy' if all_healthy else 'degraded'
    
    return Response({
        'overall_status': overall_status,
        'components': latest_statuses,
        'timestamp': timezone.now()
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def HealthCheck(request):
    """Simple health check endpoint."""
    return Response({
        'status': 'healthy',
        'service': 'Talaqi Transport Tracker API',
        'version': '1.0.0',
        'timestamp': timezone.now()
    })


# Custom pagination class for better control
class StandardResultsSetPagination(PageNumberPagination):
    """Standard pagination with larger page sizes."""
    page_size = 50
    page_size_query_param = 'page_size'
    max_page_size = 1000
