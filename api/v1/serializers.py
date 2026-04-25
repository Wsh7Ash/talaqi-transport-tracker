"""
Serializers for Talaqi Transport Tracker API v1.

This module defines all serializers for converting model instances
to JSON and vice versa for the API.
"""

from rest_framework import serializers
from django.contrib.gis.geos import Point
from models.database import (
    VehiclePosition, Route, Stop, Trip, ServiceAlert,
    CrowdReport, Geofence, SystemStatus
)


class VehiclePositionSerializer(serializers.ModelSerializer):
    """Serializer for vehicle position data."""
    class Meta:
        model = VehiclePosition
        fields = [
            'vehicle_id', 'trip', 'route', 'direction_id',
            'latitude', 'longitude', 'bearing', 'speed',
            'current_status', 'congestion_level', 'occupancy_status',
            'timestamp'
        ]
        read_only_fields = ['created_at']
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        
        # Include related data
        if instance.trip:
            data['trip_info'] = {
                'trip_id': instance.trip.trip_id,
                'trip_headsign': instance.trip.trip_headsign
            }
        
        if instance.route:
            data['route_info'] = {
                'route_id': instance.route.route_id,
                'short_name': instance.route.short_name,
                'long_name': instance.route.long_name,
                'color': instance.route.color
            }
        
        return data


class RouteSerializer(serializers.ModelSerializer):
    """Serializer for route information."""
    agency_name = serializers.CharField(source='agency.name', read_only=True)
    
    class Meta:
        model = Route
        fields = [
            'route_id', 'agency', 'short_name', 'long_name', 'desc',
            'route_type', 'url', 'color', 'text_color',
            'continuous_pickup', 'continuous_drop_off',
            'created_at', 'updated_at'
        ]
        depth = 1


class StopSerializer(serializers.ModelSerializer):
    """Serializer for stop information."""
    
    class Meta:
        model = Stop
        fields = [
            'stop_id', 'code', 'name', 'desc', 'lat', 'lon',
            'zone_id', 'url', 'location_type', 'parent_station',
            'timezone', 'wheelchair_boarding', 'stop_area_id',
            'geofence_id'
        ]
        read_only_fields = ['created_at', 'updated_at']


class TripSerializer(serializers.ModelSerializer):
    """Serializer for trip information."""
    route_info = RouteSerializer(source='route', read_only=True)
    
    class Meta:
        model = Trip
        fields = [
            'trip_id', 'route', 'service_id', 'trip_headsign',
            'trip_short_name', 'direction_id', 'block_id',
            'shape_id', 'wheelchair_accessible', 'bikes_allowed',
            'booking_rule_id', 'created_at', 'updated_at'
        ]
        depth = 1


class StopTimeSerializer(serializers.ModelSerializer):
    """Serializer for stop time information."""
    stop_name = serializers.CharField(source='stop.name', read_only=True)
    
    class Meta:
        model = StopTime  # You need to import this from models
        fields = [
            'trip', 'arrival_time', 'departure_time', 'stop',
            'stop_sequence', 'stop_headsign', 'pickup_type',
            'drop_off_type', 'continuous_pickup',
            'continuous_drop_off', 'shape_dist_traveled', 'timepoint'
        ]
        depth = 1


class ServiceAlertSerializer(serializers.ModelSerializer):
    """Serializer for service alerts."""
    agency_name = serializers.CharField(source='agency.name', read_only=True)
    route_info = RouteSerializer(source='route', read_only=True)
    stop_name = serializers.CharField(source='stop.name', read_only=True)
    
    class Meta:
        model = ServiceAlert
        fields = [
            'id', 'agency', 'route', 'stop', 'cause', 'effect',
            'header_text', 'description_text', 'url',
            'start_time', 'end_time', 'is_active', 'severity',
            'created_at', 'updated_at'
        ]
        depth = 1


class CrowdReportSerializer(serializers.ModelSerializer):
    """Serializer for crowd reports."""
    user_email = serializers.CharField(source='user.email', read_only=True)
    verified_by_email = serializers.CharField(source='verified_by.email', read_only=True)
    
    class Meta:
        model = CrowdReport
        fields = [
            'id', 'user', 'report_type', 'latitude', 'longitude',
            'address', 'description', 'vehicle_id', 'route_id',
            'stop_id', 'image', 'is_verified', 'verified_by',
            'verification_notes', 'reported_at', 'verified_at',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'user': {'required': False}  # User will be set from request
        }


class GeofenceSerializer(serializers.ModelSerializer):
    """Serializer for geofence information."""
    
    class Meta:
        model = Geofence
        fields = [
            'geofence_id', 'name', 'description', 'geometry',
            'geofence_type', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class SystemStatusSerializer(serializers.ModelSerializer):
    """Serializer for system status information."""
    
    class Meta:
        model = SystemStatus
        fields = [
            'id', 'component', 'status', 'message', 'details',
            'response_time', 'error_rate', 'last_check',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


# Create a simple StopTime model for the serializer
class SimpleStopTime:
    """Simple stop time model for serialization."""
    def __init__(self, stop_time_instance):
        self.trip = stop_time_instance.trip
        self.arrival_time = stop_time_instance.arrival_time
        self.departure_time = stop_time_instance.departure_time
        self.stop = stop_time_instance.stop
        self.stop_sequence = stop_time_instance.stop_sequence
        self.stop_headsign = stop_time_instance.stop_headsign
        self.pickup_type = stop_time_instance.pickup_type
        self.drop_off_type = stop_time_instance.drop_off_type
        self.continuous_pickup = stop_time_instance.continuous_pickup
        self.continuous_drop_off = stop_time_instance.continuous_drop_off
        self.shape_dist_traveled = stop_time_instance.shape_dist_traveled
        self.timepoint = stop_time_instance.timepoint
