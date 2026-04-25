"""
GTFS-Flex parser for flexible transit data.

This module handles parsing and processing of GTFS-Flex files
to support flexible transit services like on-demand buses
and dynamic routing.
"""

import pandas as pd
import csv
import json
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import logging
from datetime import datetime, time
import pytz

logger = logging.getLogger(__name__)


class GTFSFlexParser:
    """
    Parser for GTFS-Flex flexible transit data.
    
    This class handles reading and parsing GTFS-Flex files
    to support flexible transit operations.
    """
    
    def __init__(self, data_dir: str):
        """
        Initialize the GTFS-Flex parser.
        
        Args:
            data_dir: Directory containing GTFS-Flex files
        """
        self.data_dir = Path(data_dir)
        self.routes = {}
        self.trips = {}
        self.stops = {}
        self.stop_times = {}
        self.vehicle_positions = {}
        self.booking_rules = {}
        self.stop_areas = {}
        self.geofences = {}
        
        self._load_all_files()
    
    def _load_all_files(self):
        """Load all GTFS-Flex files."""
        try:
            self._load_routes()
            self._load_trips()
            self._load_stops()
            self._load_stop_times()
            self._load_vehicle_positions()
            self._load_booking_rules()
            self._load_stop_areas()
            self._load_geofences()
            
            logger.info(f"GTFS-Flex data loaded from {self.data_dir}")
            
        except Exception as e:
            logger.error(f"Failed to load GTFS-Flex data: {e}")
            raise
    
    def _load_routes(self):
        """Load routes.txt file."""
        file_path = self.data_dir / "routes.txt"
        if not file_path.exists():
            logger.warning("routes.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.routes[row['route_id']] = {
                    'route_id': row['route_id'],
                    'agency_id': row.get('agency_id', ''),
                    'route_short_name': row.get('route_short_name', ''),
                    'route_long_name': row.get('route_long_name', ''),
                    'route_desc': row.get('route_desc', ''),
                    'route_type': row['route_type'],
                    'route_url': row.get('route_url', ''),
                    'route_color': row.get('route_color', ''),
                    'route_text_color': row.get('route_text_color', ''),
                    'continuous_pickup': row.get('continuous_pickup', 0),
                    'continuous_drop_off': row.get('continuous_drop_off', 0)
                }
            
            logger.info(f"Loaded {len(self.routes)} routes")
            
        except Exception as e:
            logger.error(f"Failed to load routes: {e}")
    
    def _load_trips(self):
        """Load trips.txt file."""
        file_path = self.data_dir / "trips.txt"
        if not file_path.exists():
            logger.warning("trips.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.trips[row['trip_id']] = {
                    'route_id': row['route_id'],
                    'service_id': row['service_id'],
                    'trip_id': row['trip_id'],
                    'trip_headsign': row.get('trip_headsign', ''),
                    'trip_short_name': row.get('trip_short_name', ''),
                    'direction_id': row.get('direction_id', ''),
                    'block_id': row.get('block_id', ''),
                    'shape_id': row.get('shape_id', ''),
                    'wheelchair_accessible': row.get('wheelchair_accessible', 0),
                    'bikes_allowed': row.get('bikes_allowed', 0)
                }
            
            logger.info(f"Loaded {len(self.trips)} trips")
            
        except Exception as e:
            logger.error(f"Failed to load trips: {e}")
    
    def _load_stops(self):
        """Load stops.txt file."""
        file_path = self.data_dir / "stops.txt"
        if not file_path.exists():
            logger.warning("stops.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.stops[row['stop_id']] = {
                    'stop_id': row['stop_id'],
                    'stop_code': row.get('stop_code', ''),
                    'stop_name': row['stop_name'],
                    'stop_desc': row.get('stop_desc', ''),
                    'stop_lat': float(row['stop_lat']),
                    'stop_lon': float(row['stop_lon']),
                    'zone_id': row.get('zone_id', ''),
                    'stop_url': row.get('stop_url', ''),
                    'location_type': row.get('location_type', 0),
                    'parent_station': row.get('parent_station', ''),
                    'stop_timezone': row.get('stop_timezone', ''),
                    'wheelchair_boarding': row.get('wheelchair_boarding', 0),
                    'platform_code': row.get('platform_code', '')
                }
            
            logger.info(f"Loaded {len(self.stops)} stops")
            
        except Exception as e:
            logger.error(f"Failed to load stops: {e}")
    
    def _load_stop_times(self):
        """Load stop_times.txt file."""
        file_path = self.data_dir / "stop_times.txt"
        if not file_path.exists():
            logger.warning("stop_times.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                trip_id = row['trip_id']
                if trip_id not in self.stop_times:
                    self.stop_times[trip_id] = []
                
                self.stop_times[trip_id].append({
                    'trip_id': trip_id,
                    'arrival_time': row['arrival_time'],
                    'departure_time': row['departure_time'],
                    'stop_id': row['stop_id'],
                    'stop_sequence': int(row['stop_sequence']),
                    'stop_headsign': row.get('stop_headsign', ''),
                    'pickup_type': row.get('pickup_type', 0),
                    'drop_off_type': row.get('drop_off_type', 0),
                    'continuous_pickup': row.get('continuous_pickup', ''),
                    'continuous_drop_off': row.get('continuous_drop_off', ''),
                    'shape_dist_traveled': row.get('shape_dist_traveled', ''),
                    'timepoint': row.get('timepoint', 1)
                })
            
            # Sort stop times by sequence
            for trip_id in self.stop_times:
                self.stop_times[trip_id].sort(key=lambda x: x['stop_sequence'])
            
            logger.info(f"Loaded stop times for {len(self.stop_times)} trips")
            
        except Exception as e:
            logger.error(f"Failed to load stop times: {e}")
    
    def _load_vehicle_positions(self):
        """Load vehicle_positions.txt file."""
        file_path = self.data_dir / "vehicle_positions.txt"
        if not file_path.exists():
            logger.warning("vehicle_positions.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.vehicle_positions[row['vehicle_id']] = {
                    'vehicle_id': row['vehicle_id'],
                    'trip_id': row.get('trip_id', ''),
                    'route_id': row.get('route_id', ''),
                    'direction_id': row.get('direction_id', ''),
                    'latitude': float(row['latitude']),
                    'longitude': float(row['longitude']),
                    'bearing': float(row.get('bearing', 0)),
                    'speed': float(row.get('speed', 0)),
                    'timestamp': row.get('timestamp', ''),
                    'current_status': row.get('current_status', 0),
                    'congestion_level': row.get('congestion_level', 0),
                    'occupancy_status': row.get('occupancy_status', 0)
                }
            
            logger.info(f"Loaded {len(self.vehicle_positions)} vehicle positions")
            
        except Exception as e:
            logger.error(f"Failed to load vehicle positions: {e}")
    
    def _load_booking_rules(self):
        """Load booking_rules.txt file."""
        file_path = self.data_dir / "booking_rules.txt"
        if not file_path.exists():
            logger.warning("booking_rules.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.booking_rules[row['booking_rule_id']] = {
                    'booking_rule_id': row['booking_rule_id'],
                    'booking_type': row['booking_type'],
                    'prior_notice_duration_min': int(row.get('prior_notice_duration_min', 0)),
                    'prior_notice_duration_max': int(row.get('prior_notice_duration_max', 0)),
                    'prior_notice_last_day': row.get('prior_notice_last_day', ''),
                    'prior_notice_start_time': row.get('prior_notice_start_time', ''),
                    'prior_notice_end_time': row.get('prior_notice_end_time', ''),
                    'prior_notice_service_id': row.get('prior_notice_service_id', ''),
                    'booking_message': row.get('booking_message', '')
                }
            
            logger.info(f"Loaded {len(self.booking_rules)} booking rules")
            
        except Exception as e:
            logger.error(f"Failed to load booking rules: {e}")
    
    def _load_stop_areas(self):
        """Load stop_areas.txt file."""
        file_path = self.data_dir / "stop_areas.txt"
        if not file_path.exists():
            logger.warning("stop_areas.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.stop_areas[row['stop_area_id']] = {
                    'stop_area_id': row['stop_area_id'],
                    'stop_area_name': row['stop_area_name'],
                    'stop_area_geom': row.get('stop_area_geom', ''),
                    'stop_area_type': row.get('stop_area_type', 0)
                }
            
            logger.info(f"Loaded {len(self.stop_areas)} stop areas")
            
        except Exception as e:
            logger.error(f"Failed to load stop areas: {e}")
    
    def _load_geofences(self):
        """Load geofences.txt file."""
        file_path = self.data_dir / "geofences.txt"
        if not file_path.exists():
            logger.warning("geofences.txt not found")
            return
        
        try:
            df = pd.read_csv(file_path)
            for _, row in df.iterrows():
                self.geofences[row['geofence_id']] = {
                    'geofence_id': row['geofence_id'],
                    'geofence_type': row['geofence_type'],
                    'geofence_geom': row['geofence_geom'],
                    'name': row.get('name', ''),
                    'active': row.get('active', 1)
                }
            
            logger.info(f"Loaded {len(self.geofences)} geofences")
            
        except Exception as e:
            logger.error(f"Failed to load geofences: {e}")
    
    def get_route_by_id(self, route_id: str) -> Optional[Dict]:
        """Get route information by ID."""
        return self.routes.get(route_id)
    
    def get_trip_by_id(self, trip_id: str) -> Optional[Dict]:
        """Get trip information by ID."""
        return self.trips.get(trip_id)
    
    def get_stop_by_id(self, stop_id: str) -> Optional[Dict]:
        """Get stop information by ID."""
        return self.stops.get(stop_id)
    
    def get_trip_stops(self, trip_id: str) -> List[Dict]:
        """Get all stops for a trip."""
        return self.stop_times.get(trip_id, [])
    
    def get_vehicle_position(self, vehicle_id: str) -> Optional[Dict]:
        """Get current vehicle position."""
        return self.vehicle_positions.get(vehicle_id)
    
    def get_routes_by_location(self, lat: float, lon: float, radius_meters: float = 1000) -> List[Dict]:
        """
        Get routes within a certain radius of a location.
        
        Args:
            lat: Latitude
            lon: Longitude
            radius_meters: Search radius in meters
        
        Returns:
            List of nearby routes
        """
        from geopy.distance import geodesic
        
        nearby_routes = []
        target_point = (lat, lon)
        
        for route_id, route in self.routes.items():
            # Get stops for this route
            route_stops = []
            for trip_id, trip in self.trips.items():
                if trip['route_id'] == route_id:
                    route_stops.extend(self.get_trip_stops(trip_id))
            
            # Check if any stop is within radius
            for stop_time in route_stops:
                stop = self.get_stop_by_id(stop_time['stop_id'])
                if stop:
                    stop_point = (stop['stop_lat'], stop['stop_lon'])
                    distance = geodesic(target_point, stop_point).meters
                    
                    if distance <= radius_meters:
                        nearby_routes.append({
                            'route': route,
                            'distance': distance,
                            'nearest_stop': stop
                        })
                        break
        
        # Sort by distance
        nearby_routes.sort(key=lambda x: x['distance'])
        return nearby_routes
    
    def get_stops_by_location(self, lat: float, lon: float, radius_meters: float = 500) -> List[Dict]:
        """
        Get stops within a certain radius of a location.
        
        Args:
            lat: Latitude
            lon: Longitude
            radius_meters: Search radius in meters
        
        Returns:
            List of nearby stops with distances
        """
        from geopy.distance import geodesic
        
        nearby_stops = []
        target_point = (lat, lon)
        
        for stop_id, stop in self.stops.items():
            stop_point = (stop['stop_lat'], stop['stop_lon'])
            distance = geodesic(target_point, stop_point).meters
            
            if distance <= radius_meters:
                nearby_stops.append({
                    'stop': stop,
                    'distance': distance
                })
        
        # Sort by distance
        nearby_stops.sort(key=lambda x: x['distance'])
        return nearby_stops
    
    def get_trip_schedule(self, trip_id: str) -> List[Dict]:
        """
        Get detailed schedule for a trip.
        
        Args:
            trip_id: Trip ID
        
        Returns:
            List of scheduled stops with timing
        """
        trip = self.get_trip_by_id(trip_id)
        if not trip:
            return []
        
        schedule = []
        stop_times = self.get_trip_stops(trip_id)
        
        for stop_time in stop_times:
            stop = self.get_stop_by_id(stop_time['stop_id'])
            if stop:
                schedule_item = {
                    'stop': stop,
                    'arrival_time': stop_time['arrival_time'],
                    'departure_time': stop_time['departure_time'],
                    'stop_sequence': stop_time['stop_sequence'],
                    'pickup_type': stop_time['pickup_type'],
                    'drop_off_type': stop_time['drop_off_type']
                }
                schedule.append(schedule_item)
        
        return schedule
    
    def validate_flexible_service(self, trip_id: str, pickup_location: Dict, dropoff_location: Dict) -> Dict:
        """
        Validate if a flexible service can serve the requested locations.
        
        Args:
            trip_id: Trip ID
            pickup_location: {'lat': float, 'lon': float}
            dropoff_location: {'lat': float, 'lon': float}
        
        Returns:
            Validation result with service availability
        """
        trip = self.get_trip_by_id(trip_id)
        if not trip:
            return {'valid': False, 'reason': 'Trip not found'}
        
        route = self.get_route_by_id(trip['route_id'])
        if not route:
            return {'valid': False, 'reason': 'Route not found'}
        
        # Check if route supports flexible pickup/dropoff
        continuous_pickup = route.get('continuous_pickup', 0)
        continuous_dropoff = route.get('continuous_drop_off', 0)
        
        # Check geofences if available
        pickup_valid = True
        dropoff_valid = True
        
        if self.geofences:
            pickup_valid = self._is_point_in_geofences(
                pickup_location['lat'], pickup_location['lon']
            )
            dropoff_valid = self._is_point_in_geofences(
                dropoff_location['lat'], dropoff_location['lon']
            )
        
        validation_result = {
            'valid': pickup_valid and dropoff_valid,
            'continuous_pickup': continuous_pickup,
            'continuous_dropoff': continuous_dropoff,
            'pickup_valid': pickup_valid,
            'dropoff_valid': dropoff_valid,
            'route_info': route
        }
        
        return validation_result
    
    def _is_point_in_geofences(self, lat: float, lon: float) -> bool:
        """Check if a point is within any active geofence."""
        # Simplified geofence check - in production, use proper GIS libraries
        for geofence_id, geofence in self.geofences.items():
            if geofence.get('active', 1):
                # For now, assume all geofences are valid
                # In production, parse geofence_geom and check point inclusion
                return True
        return True
    
    def export_to_json(self, output_file: str):
        """Export all GTFS-Flex data to JSON file."""
        data = {
            'routes': self.routes,
            'trips': self.trips,
            'stops': self.stops,
            'stop_times': self.stop_times,
            'vehicle_positions': self.vehicle_positions,
            'booking_rules': self.booking_rules,
            'stop_areas': self.stop_areas,
            'geofences': self.geofences
        }
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"GTFS-Flex data exported to {output_file}")
    
    def get_statistics(self) -> Dict:
        """Get statistics about the loaded GTFS-Flex data."""
        return {
            'routes_count': len(self.routes),
            'trips_count': len(self.trips),
            'stops_count': len(self.stops),
            'vehicle_positions_count': len(self.vehicle_positions),
            'booking_rules_count': len(self.booking_rules),
            'stop_areas_count': len(self.stop_areas),
            'geofences_count': len(self.geofences),
            'data_directory': str(self.data_dir)
        }
