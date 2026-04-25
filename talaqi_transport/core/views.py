"""
Core views for Talaqi Transport Tracker web interface.

This module contains all views for the web dashboard and
user interface for the GTFS-Flex transport monitoring system.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.http import require_POST
from django.utils import timezone
from django.db.models import Count, Avg

from models.database import Route, Stop, VehiclePosition, ServiceAlert, CrowdReport
from .forms import CrowdReportForm, UserRegistrationForm


def home(request):
    """Home page with system overview."""
    # Get system statistics
    total_routes = Route.objects.count()
    total_stops = Stop.objects.count()
    active_vehicles = VehiclePosition.objects.filter(
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=5)
    ).count()
    recent_alerts = ServiceAlert.objects.filter(
        is_active=True,
        start_time__gte=timezone.now() - timezone.timedelta(hours=24)
    ).count()
    
    context = {
        'total_routes': total_routes,
        'total_stops': total_stops,
        'active_vehicles': active_vehicles,
        'recent_alerts': recent_alerts,
    }
    
    return render(request, 'core/home.html', context)


def dashboard(request):
    """Main dashboard with real-time information."""
    # Get recent vehicle positions
    recent_positions = VehiclePosition.objects.filter(
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=10)
    ).select_related('route', 'trip').order_by('-timestamp')[:50]
    
    # Get active service alerts
    active_alerts = ServiceAlert.objects.filter(
        is_active=True
    ).select_related('agency', 'route', 'stop').order_by('-start_time')
    
    # Get route statistics
    route_stats = Route.objects.annotate(
        vehicle_count=Count('vehicleposition')
    ).order_by('-vehicle_count')[:10]
    
    context = {
        'recent_positions': recent_positions,
        'active_alerts': active_alerts,
        'route_stats': route_stats,
    }
    
    return render(request, 'core/dashboard.html', context)


def routes(request):
    """Routes listing page."""
    routes = Route.objects.select_related('agency').all()
    
    # Filter by agency if provided
    agency_id = request.GET.get('agency')
    if agency_id:
        routes = routes.filter(agency_id=agency_id)
    
    context = {
        'routes': routes,
        'selected_agency': agency_id,
    }
    
    return render(request, 'core/routes.html', context)


def route_detail(request, route_id):
    """Detailed route information."""
    route = get_object_or_404(Route, route_id=route_id)
    
    # Get current vehicle positions for this route
    current_positions = VehiclePosition.objects.filter(
        route=route,
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=5)
    ).select_related('trip').order_by('-timestamp')
    
    # Get recent alerts for this route
    recent_alerts = ServiceAlert.objects.filter(
        route=route,
        start_time__gte=timezone.now() - timezone.timedelta(days=7)
    ).order_by('-start_time')
    
    context = {
        'route': route,
        'current_positions': current_positions,
        'recent_alerts': recent_alerts,
    }
    
    return render(request, 'core/route_detail.html', context)


def stops(request):
    """Stops listing page."""
    stops = Stop.objects.all()
    
    # Filter by zone if provided
    zone_id = request.GET.get('zone')
    if zone_id:
        stops = stops.filter(zone_id=zone_id)
    
    context = {
        'stops': stops,
        'selected_zone': zone_id,
    }
    
    return render(request, 'core/stops.html', context)


def stop_detail(request, stop_id):
    """Detailed stop information."""
    stop = get_object_or_404(Stop, stop_id=stop_id)
    
    # Get recent vehicle arrivals at this stop
    recent_arrivals = VehiclePosition.objects.filter(
        stop_id=stop_id,  # This would need to be adjusted based on your data model
        timestamp__gte=timezone.now() - timezone.timedelta(hours=2)
    ).order_by('-timestamp')[:20]
    
    context = {
        'stop': stop,
        'recent_arrivals': recent_arrivals,
    }
    
    return render(request, 'core/stop_detail.html', context)


@login_required
def crowd_reports(request):
    """Crowd-sourced reports management."""
    if request.method == 'POST':
        form = CrowdReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.user = request.user
            report.save()
            messages.success(request, 'Report submitted successfully!')
            return redirect('crowd_reports')
    else:
        form = CrowdReportForm()
    
    # Get user's reports
    user_reports = CrowdReport.objects.filter(
        user=request.user
    ).order_by('-reported_at')
    
    context = {
        'form': form,
        'user_reports': user_reports,
    }
    
    return render(request, 'core/crowd_reports.html', context)


@login_required
def alerts(request):
    """Service alerts management."""
    alerts = ServiceAlert.objects.filter(
        is_active=True
    ).select_related('agency', 'route', 'stop').order_by('-start_time')
    
    context = {
        'alerts': alerts,
    }
    
    return render(request, 'core/alerts.html', context)


def map_view(request):
    """Interactive map view."""
    # Get all stops and current vehicle positions
    stops = Stop.objects.all()
    vehicles = VehiclePosition.objects.filter(
        timestamp__gte=timezone.now() - timezone.timedelta(minutes=5)
    ).select_related('route')
    
    context = {
        'stops': stops,
        'vehicles': vehicles,
    }
    
    return render(request, 'core/map.html', context)


@login_required
def profile(request):
    """User profile page."""
    context = {
        'user': request.user,
    }
    
    return render(request, 'core/profile.html', context)


def register(request):
    """User registration."""
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful!')
            return redirect('home')
    else:
        form = UserRegistrationForm()
    
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """Custom login view."""
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                return redirect('home')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    return render(request, 'core/login.html', {'form': form})


@require_POST
@login_required
def submit_report(request):
    """AJAX endpoint for submitting crowd reports."""
    form = CrowdReportForm(request.POST, request.FILES)
    
    if form.is_valid():
        report = form.save(commit=False)
        report.user = request.user
        report.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Report submitted successfully',
            'report_id': str(report.id)
        })
    else:
        return JsonResponse({
            'success': False,
            'errors': form.errors
        }, status=400)


def api_status(request):
    """API status page for developers."""
    # Get system health information
    from api.v1.views import SystemStatus
    
    # This would call the SystemStatus view function
    # For now, return basic status
    context = {
        'api_version': '1.0.0',
        'status': 'operational',
        'last_check': timezone.now(),
    }
    
    return render(request, 'core/api_status.html', context)
