// Main JavaScript file for Talaqi Transport Tracker

// Global variables
let map;
let vehicleMarkers = [];
let stopMarkers = [];
let updateInterval;

// Initialize map when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeMap();
    startRealTimeUpdates();
});

// Initialize Leaflet map
function initializeMap() {
    if (document.getElementById('map')) {
        map = L.map('map').setView([31.9539, 35.9106], 12);
        
        // Add OpenStreetMap tiles
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors',
            maxZoom: 19,
        }).addTo(map);
        
        // Load initial data
        loadVehiclePositions();
        loadStops();
    }
}

// Load vehicle positions
async function loadVehiclePositions() {
    try {
        const response = await fetch('/api/v1/vehicles/');
        const vehicles = await response.json();
        
        // Clear existing markers
        vehicleMarkers.forEach(marker => map.removeLayer(marker));
        vehicleMarkers = [];
        
        // Add markers for each vehicle
        vehicles.results.forEach(vehicle => {
            if (vehicle.latitude && vehicle.longitude) {
                const marker = L.marker([vehicle.latitude, vehicle.longitude], {
                    icon: getVehicleIcon(vehicle.current_status)
                });
                
                marker.bindPopup(`
                    <div class="vehicle-popup">
                        <strong>Vehicle: ${vehicle.vehicle_id}</strong><br>
                        <strong>Status:</strong> ${getStatusText(vehicle.current_status)}<br>
                        <strong>Route:</strong> ${vehicle.route_info?.short_name || 'N/A'}<br>
                        <strong>Speed:</strong> ${vehicle.speed || 0} km/h<br>
                        <strong>Last Update:</strong> ${new Date(vehicle.timestamp).toLocaleString()}
                    </div>
                `);
                
                marker.addTo(map);
                vehicleMarkers.push(marker);
            }
        });
    } catch (error) {
        console.error('Error loading vehicle positions:', error);
    }
}

// Load stops
async function loadStops() {
    try {
        const response = await fetch('/api/v1/stops/');
        const stops = await response.json();
        
        // Clear existing markers
        stopMarkers.forEach(marker => map.removeLayer(marker));
        stopMarkers = [];
        
        // Add markers for each stop
        stops.results.forEach(stop => {
            if (stop.lat && stop.lon) {
                const marker = L.marker([stop.lat, stop.lon], {
                    icon: getStopIcon()
                });
                
                marker.bindPopup(`
                    <div class="stop-popup">
                        <strong>${stop.name}</strong><br>
                        <strong>Zone:</strong> ${stop.zone_id || 'N/A'}<br>
                        <strong>Type:</strong> ${getLocationTypeText(stop.location_type)}<br>
                        <strong>Wheelchair Accessible:</strong> ${stop.wheelchair_boarding ? 'Yes' : 'No'}
                    </div>
                `);
                
                marker.addTo(map);
                stopMarkers.push(marker);
            }
        });
    } catch (error) {
        console.error('Error loading stops:', error);
    }
}

// Get vehicle icon based on status
function getVehicleIcon(status) {
    const iconClass = status === 2 ? 'in-transit' : 'stopped';
    return L.divIcon({
        className: `vehicle-marker ${iconClass}`,
        html: `<div class="vehicle-marker ${iconClass}"></div>`,
        iconSize: [20, 20],
        iconAnchor: [10, 10]
    });
}

// Get stop icon
function getStopIcon() {
    return L.divIcon({
        className: 'stop-marker',
        html: '<div class="stop-marker"></div>',
        iconSize: [16, 16],
        iconAnchor: [8, 8]
    });
}

// Get status text
function getStatusText(status) {
    const statusMap = {
        0: 'INCOMING_AT',
        1: 'STOPPED_AT',
        2: 'IN_TRANSIT_TO',
        3: 'INCOMING_AT',
        4: 'STOPPED_AT',
        5: 'IN_TRANSIT_TO'
    };
    return statusMap[status] || 'UNKNOWN';
}

// Get location type text
function getLocationTypeText(type) {
    const typeMap = {
        0: 'Stop',
        1: 'Station',
        2: 'Entrance/Exit',
        3: 'Generic Node',
        4: 'Boarding Area'
    };
    return typeMap[type] || 'Unknown';
}

// Start real-time updates
function startRealTimeUpdates() {
    // Update every 30 seconds
    updateInterval = setInterval(() => {
        if (document.getElementById('map')) {
            loadVehiclePositions();
            updateSystemStatus();
        }
    }, 30000);
}

// Update system status
async function updateSystemStatus() {
    try {
        const response = await fetch('/api/v1/system-status/');
        const status = await response.json();
        
        updateStatusIndicators(status);
    } catch (error) {
        console.error('Error updating system status:', error);
    }
}

// Update status indicators on the page
function updateStatusIndicators(status) {
    const indicators = document.querySelectorAll('.status-indicator');
    
    Object.keys(status.components || {}).forEach(component => {
        const componentStatus = status.components[component];
        const indicator = document.querySelector(`[data-component="${component}"]`);
        
        if (indicator) {
            indicator.className = `status-indicator status-${componentStatus.status}`;
        }
    });
}

// Handle crowd report submission
document.addEventListener('DOMContentLoaded', function() {
    const reportForm = document.getElementById('crowd-report-form');
    if (reportForm) {
        reportForm.addEventListener('submit', handleCrowdReport);
    }
});

// Handle crowd report form submission
async function handleCrowdReport(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const submitBtn = event.target.querySelector('button[type="submit"]');
    
    // Show loading state
    submitBtn.disabled = true;
    submitBtn.innerHTML = '<span class="loading-spinner"></span> Submitting...';
    
    try {
        const response = await fetch('/core/submit-report/', {
            method: 'POST',
            body: formData,
            headers: {
                'X-CSRFToken': getCookie('csrftoken')
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            showAlert('success', 'Report submitted successfully!');
            event.target.reset();
        } else {
            showAlert('danger', 'Error submitting report: ' + (result.errors || 'Unknown error'));
        }
    } catch (error) {
        showAlert('danger', 'Error submitting report: ' + error.message);
    } finally {
        // Reset button state
        submitBtn.disabled = false;
        submitBtn.innerHTML = 'Submit Report';
    }
}

// Show alert message
function showAlert(type, message) {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.parentNode.removeChild(alertDiv);
            }
        }, 5000);
    }
}

// Get CSRF token from cookies
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Geolocation helper
function getCurrentLocation() {
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            position => {
                const lat = position.coords.latitude;
                const lon = position.coords.longitude;
                
                // Center map on user's location
                if (map) {
                    map.setView([lat, lon], 15);
                    
                    // Add marker for user's location
                    L.marker([lat, lon], {
                        icon: L.divIcon({
                            className: 'user-location',
                            html: '<div class="user-marker"></div>',
                            iconSize: [20, 20],
                            iconAnchor: [10, 10]
                        })
                    }).addTo(map)
                    .bindPopup('Your current location')
                    .openPopup();
                }
                
                // Find nearby stops
                findNearbyStops(lat, lon);
            },
            error => {
                console.error('Error getting location:', error);
                showAlert('warning', 'Unable to get your location');
            }
        );
    }
}

// Find nearby stops
async function findNearbyStops(lat, lon, radius = 1000) {
    try {
        const response = await fetch(`/api/v1/nearby-stops/?lat=${lat}&lon=${lon}&radius=${radius}`);
        const stops = await response.json();
        
        // Highlight nearby stops on map
        stopMarkers.forEach(marker => {
            const stopData = marker.getPopup().getContent();
            if (stopData.includes('Stop') || stopData.includes('Station')) {
                marker.setIcon(getHighlightedStopIcon());
            }
        });
        
        showAlert('info', `Found ${stops.length} nearby stops`);
    } catch (error) {
        console.error('Error finding nearby stops:', error);
    }
}

// Get highlighted stop icon
function getHighlightedStopIcon() {
    return L.divIcon({
        className: 'stop-marker highlighted',
        html: '<div class="stop-marker highlighted"></div>',
        iconSize: [20, 20],
        iconAnchor: [10, 10]
    });
}

// Cleanup on page unload
window.addEventListener('beforeunload', function() {
    if (updateInterval) {
        clearInterval(updateInterval);
    }
});

// Export functions for use in other scripts
window.TalaqiTransport = {
    map: map,
    loadVehiclePositions,
    loadStops,
    getCurrentLocation,
    findNearbyStops
};
