"""
Forms for Talaqi Transport Tracker web interface.

This module contains all Django forms for user input
validation and data submission.
"""

from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from models.database import CrowdReport


class UserRegistrationForm(UserCreationForm):
    """User registration form with additional fields."""
    email = forms.EmailField(required=True)
    phone_number = forms.CharField(max_length=20, required=False)
    is_transport_operator = forms.BooleanField(required=False, initial=False)
    organization = forms.CharField(max_length=200, required=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2', 
                  'phone_number', 'is_transport_operator', 'organization')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone_number = self.cleaned_data['phone_number']
        user.is_transport_operator = self.cleaned_data['is_transport_operator']
        user.organization = self.cleaned_data['organization']
        
        if commit:
            user.save()
        
        return user


class CrowdReportForm(forms.ModelForm):
    """Form for submitting crowd-sourced reports."""
    
    class Meta:
        model = CrowdReport
        fields = [
            'report_type', 'latitude', 'longitude', 'address',
            'description', 'vehicle_id', 'route_id', 'stop_id', 'image'
        ]
        widgets = {
            'latitude': forms.NumberInput(attrs={
                'step': '0.000001',
                'placeholder': '31.9539'
            }),
            'longitude': forms.NumberInput(attrs={
                'step': '0.000001',
                'placeholder': '35.9106'
            }),
            'description': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Describe what you observed...'
            }),
            'report_type': forms.Select(choices=CrowdReport._meta.get_field('report_type').choices),
            'address': forms.TextInput(attrs={
                'placeholder': 'Optional: Enter address or location description'
            })
        }
    
    def clean_latitude(self):
        """Validate latitude."""
        lat = self.cleaned_data.get('latitude')
        if lat is not None and (lat < -90 or lat > 90):
            raise forms.ValidationError('Latitude must be between -90 and 90 degrees.')
        return lat
    
    def clean_longitude(self):
        """Validate longitude."""
        lon = self.cleaned_data.get('longitude')
        if lon is not None and (lon < -180 or lon > 180):
            raise forms.ValidationError('Longitude must be between -180 and 180 degrees.')
        return lon


class RouteFilterForm(forms.Form):
    """Form for filtering routes."""
    agency = forms.CharField(required=False)
    route_type = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'All Types'),
            ('0', 'Tram, Streetcar, Light Rail'),
            ('1', 'Subway, Metro'),
            ('2', 'Rail'),
            ('3', 'Bus'),
            ('4', 'Ferry'),
            ('5', 'Cable Car'),
            ('6', 'Gondola, Suspended Rail Car'),
            ('7', 'Funicular'),
            ('11', 'Trolleybus'),
            ('12', 'Monorail')
        ]
    )
    has_flexible_service = forms.BooleanField(required=False)


class StopFilterForm(forms.Form):
    """Form for filtering stops."""
    zone_id = forms.CharField(required=False)
    location_type = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'All Types'),
            ('0', 'Stop'),
            ('1', 'Station'),
            ('2', 'Entrance/Exit'),
            ('3', 'Generic Node'),
            ('4', 'Boarding Area')
        ]
    )
    wheelchair_accessible = forms.BooleanField(required=False)


class VehicleFilterForm(forms.Form):
    """Form for filtering vehicle positions."""
    route = forms.CharField(required=False)
    current_status = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'All Status'),
            ('0', 'INCOMING_AT'),
            ('1', 'STOPPED_AT'),
            ('2', 'IN_TRANSIT_TO'),
            ('3', 'INCOMING_AT'),
            ('4', 'STOPPED_AT'),
            ('5', 'IN_TRANSIT_TO'),
        ]
    )
    direction_id = forms.IntegerField(required=False)


class AlertFilterForm(forms.Form):
    """Form for filtering service alerts."""
    agency = forms.CharField(required=False)
    severity = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'All Severities'),
            ('unknown', 'Unknown'),
            ('minor', 'Minor'),
            ('moderate', 'Moderate'),
            ('severe', 'Severe'),
        ]
    )
    is_active = forms.BooleanField(required=False, initial=True)


class UserUpdateForm(forms.ModelForm):
    """Form for updating user profile."""
    
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone_number', 'organization']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make email field required
        self.fields['email'].required = True
