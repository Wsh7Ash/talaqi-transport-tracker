"""
URL configuration for talaqi_transport project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # API endpoints
    path('api/v1/', include('talaqi_transport.api.urls')),
    
    # API documentation
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    
    # Web interface
    path('', include('talaqi_transport.core.urls')),
]

# Serve static files during development
if settings.DEBUG:
    urlpatterns += [
        path('static/', static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)),
    ]
