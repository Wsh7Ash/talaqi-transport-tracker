"""
Database models for Talaqi Transport Tracker.

This module defines the core database models for the GTFS-Flex
public transport monitoring system.
"""

from django.contrib.gis.db import models as gis_models
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
import uuid


class User(AbstractUser):
    """Extended user model for transport system users."""
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=20, blank=True)
    is_transport_operator = models.BooleanField(default=False)
    organization = models.CharField(max_length=200, blank=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []


class Agency(models.Model):
    """Transit agency information."""
    agency_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    url = models.URLField(blank=True)
    timezone = models.CharField(max_length=50)
    lang = models.CharField(max_length=10, default='en')
    phone = models.CharField(max_length=50, blank=True)
    fare_url = models.URLField(blank=True)
    email = models.EmailField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Agencies"
    
    def __str__(self):
        return self.name


class Route(models.Model):
    """Transit route information."""
    route_id = models.CharField(max_length=50, unique=True)
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='routes')
    short_name = models.CharField(max_length=50)
    long_name = models.CharField(max_length=200)
    desc = models.TextField(blank=True)
    route_type = models.IntegerField()
    url = models.URLField(blank=True)
    color = models.CharField(max_length=10, blank=True)
    text_color = models.CharField(max_length=10, blank=True)
    
    # GTFS-Flex specific fields
    continuous_pickup = models.IntegerField(default=0)
    continuous_drop_off = models.IntegerField(default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Routes"
    
    def __str__(self):
        return f"{self.short_name} - {self.long_name}"


class Stop(models.Model):
    """Transit stop/location information."""
    stop_id = models.CharField(max_length=50, unique=True)
    code = models.CharField(max_length=50, blank=True)
    name = models.CharField(max_length=200)
    desc = models.TextField(blank=True)
    lat = models.FloatField()
    lon = models.FloatField()
    zone_id = models.CharField(max_length=50, blank=True)
    url = models.URLField(blank=True)
    location_type = models.IntegerField(default=0)
    parent_station = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True)
    timezone = models.CharField(max_length=50, blank=True)
    wheelchair_boarding = models.IntegerField(default=0)
    
    # GTFS-Flex specific fields
    stop_area_id = models.CharField(max_length=50, blank=True)
    geofence_id = models.CharField(max_length=50, blank=True)
    
    # Geographic field for spatial queries
    location = gis_models.PointField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Stops"
        indexes = [
            models.Index(fields=['lat', 'lon']),
        ]
    
    def __str__(self):
        return self.name


class Trip(models.Model):
    """Transit trip information."""
    trip_id = models.CharField(max_length=50, unique=True)
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name='trips')
    service_id = models.CharField(max_length=50)
    trip_headsign = models.CharField(max_length=200, blank=True)
    trip_short_name = models.CharField(max_length=50, blank=True)
    direction_id = models.IntegerField(blank=True, null=True)
    block_id = models.CharField(max_length=50, blank=True)
    shape_id = models.CharField(max_length=50, blank=True)
    wheelchair_accessible = models.IntegerField(default=0)
    bikes_allowed = models.IntegerField(default=0)
    
    # GTFS-Flex specific fields
    booking_rule_id = models.CharField(max_length=50, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Trips"
    
    def __str__(self):
        return f"{self.route.short_name} - {self.trip_headsign}"


class StopTime(models.Model):
    """Stop time information for trips."""
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, related_name='stop_times')
    arrival_time = models.TimeField()
    departure_time = models.TimeField()
    stop = models.ForeignKey(Stop, on_delete=models.CASCADE, related_name='stop_times')
    stop_sequence = models.IntegerField()
    stop_headsign = models.CharField(max_length=200, blank=True)
    pickup_type = models.IntegerField(default=0)
    drop_off_type = models.IntegerField(default=0)
    
    # GTFS-Flex specific fields
    continuous_pickup = models.CharField(max_length=50, blank=True)
    continuous_drop_off = models.CharField(max_length=50, blank=True)
    shape_dist_traveled = models.FloatField(blank=True, null=True)
    timepoint = models.IntegerField(default=1)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Stop Times"
        unique_together = [['trip', 'stop', 'stop_sequence']]
    
    def __str__(self):
        return f"{self.stop.name} - {self.arrival_time}"


class VehiclePosition(models.Model):
    """Real-time vehicle position data."""
    vehicle_id = models.CharField(max_length=50, unique=True)
    trip = models.ForeignKey(Trip, on_delete=models.CASCADE, null=True, blank=True)
    route = models.ForeignKey(Route, on_delete=models.CASCADE, null=True, blank=True)
    direction_id = models.IntegerField(blank=True, null=True)
    
    # Position information
    latitude = models.FloatField()
    longitude = models.FloatField()
    bearing = models.FloatField(blank=True, null=True)
    speed = models.FloatField(blank=True, null=True)
    
    # Status information
    current_status = models.IntegerField(default=0)
    congestion_level = models.IntegerField(default=0)
    occupancy_status = models.IntegerField(default=0)
    
    # Geographic field for spatial queries
    position = gis_models.PointField()
    
    # Timestamps
    timestamp = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Vehicle Positions"
        indexes = [
            models.Index(fields=['vehicle_id', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"Vehicle {self.vehicle_id}"


class ServiceAlert(models.Model):
    """Service alerts and disruptions."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    agency = models.ForeignKey(Agency, on_delete=models.CASCADE, related_name='alerts')
    route = models.ForeignKey(Route, on_delete=models.CASCADE, null=True, blank=True, related_name='alerts')
    stop = models.ForeignKey(Stop, on_delete=models.CASCADE, null=True, blank=True, related_name='alerts')
    
    # Alert information
    cause = models.CharField(max_length=100)
    effect = models.CharField(max_length=100)
    header_text = models.CharField(max_length=200)
    description_text = models.TextField()
    url = models.URLField(blank=True)
    
    # Timing
    start_time = models.DateTimeField()
    end_time = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    severity = models.CharField(max_length=20, choices=[
        ('unknown', 'Unknown'),
        ('minor', 'Minor'),
        ('moderate', 'Moderate'),
        ('severe', 'Severe'),
    ])
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Service Alerts"
        indexes = [
            models.Index(fields=['is_active', 'start_time']),
        ]
    
    def __str__(self):
        return f"{self.severity} - {self.header_text}"


class CrowdReport(models.Model):
    """Crowd-sourced reports about transport services."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reports')
    
    # Report information
    report_type = models.CharField(max_length=50, choices=[
        ('vehicle_position', 'Vehicle Position'),
        ('service_issue', 'Service Issue'),
        ('route_info', 'Route Information'),
        ('stop_info', 'Stop Information'),
    ])
    
    # Location information
    latitude = models.FloatField()
    longitude = models.FloatField()
    address = models.CharField(max_length=500, blank=True)
    
    # Report details
    description = models.TextField()
    vehicle_id = models.CharField(max_length=50, blank=True)
    route_id = models.CharField(max_length=50, blank=True)
    stop_id = models.CharField(max_length=50, blank=True)
    
    # Media attachments
    image = models.ImageField(upload_to='reports/images/', blank=True, null=True)
    
    # Geographic field for spatial queries
    location = gis_models.PointField()
    
    # Status
    is_verified = models.BooleanField(default=False)
    verified_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='verified_reports')
    verification_notes = models.TextField(blank=True)
    
    # Timestamps
    reported_at = models.DateTimeField(default=timezone.now)
    verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Crowd Reports"
        indexes = [
            models.Index(fields=['report_type', 'is_verified']),
            models.Index(fields=['reported_at']),
        ]
    
    def __str__(self):
        return f"{self.report_type} - {self.user.email}"


class BookingRule(models.Model):
    """GTFS-Flex booking rules."""
    booking_rule_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Booking requirements
    booking_type = models.CharField(max_length=50, choices=[
        ('real_time', 'Real-time'),
        ('same_day', 'Same Day'),
        ('advance', 'Advance Booking'),
    ])
    
    prior_notice_duration_min = models.IntegerField(default=0)
    prior_notice_duration_max = models.IntegerField(default=0)
    prior_notice_last_day = models.CharField(max_length=20, blank=True)
    prior_notice_start_time = models.TimeField(blank=True, null=True)
    prior_notice_end_time = models.TimeField(blank=True, null=True)
    prior_notice_service_id = models.CharField(max_length=50, blank=True)
    
    booking_message = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Booking Rules"
    
    def __str__(self):
        return self.name


class Geofence(models.Model):
    """Geofence definitions for flexible services."""
    geofence_id = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Geofence geometry (stored as GeoJSON)
    geometry = gis_models.PolygonField()
    
    # Geofence properties
    geofence_type = models.CharField(max_length=50, choices=[
        ('pickup_area', 'Pickup Area'),
        ('dropoff_area', 'Drop-off Area'),
        ('service_area', 'Service Area'),
        ('exclusion_zone', 'Exclusion Zone'),
    ])
    
    # Status
    is_active = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Geofences"
    
    def __str__(self):
        return self.name


class SystemStatus(models.Model):
    """System status and health monitoring."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    
    # Status information
    component = models.CharField(max_length=100, choices=[
        ('gtfs_parser', 'GTFS Parser'),
        ('vehicle_monitor', 'Vehicle Monitor'),
        ('api_server', 'API Server'),
        ('database', 'Database'),
        ('redis_cache', 'Redis Cache'),
        ('background_tasks', 'Background Tasks'),
    ])
    
    status = models.CharField(max_length=20, choices=[
        ('healthy', 'Healthy'),
        ('degraded', 'Degraded'),
        ('unhealthy', 'Unhealthy'),
        ('offline', 'Offline'),
    ])
    
    message = models.TextField()
    details = models.JSONField(default=dict)
    
    # Metrics
    response_time = models.FloatField(blank=True, null=True)
    error_rate = models.FloatField(blank=True, null=True)
    last_check = models.DateTimeField(default=timezone.now)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "System Status"
        indexes = [
            models.Index(fields=['component', 'last_check']),
        ]
    
    def __str__(self):
        return f"{self.component} - {self.status}"
