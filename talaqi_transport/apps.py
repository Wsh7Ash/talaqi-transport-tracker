"""
Django app configuration for Talaqi Transport Tracker.
"""

from django.apps import AppConfig


class CoreConfig(AppConfig):
    """Core app configuration."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'talaqi_transport.core'
    verbose_name = 'Core'


class ApiConfig(AppConfig):
    """API app configuration."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'talaqi_transport.api'
    verbose_name = 'API'
