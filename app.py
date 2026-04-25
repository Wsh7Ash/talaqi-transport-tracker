"""
Django web application for Jordanian Talaqi Public Transport Tracker

This is the main Django application that provides web interface
for the GTFS-Flex based public transport monitoring system.
"""

import os
import django
from django.conf import settings
from django.core.management import execute_from_command_line

# Set default Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'talaqi_transport.settings')

def main():
    """Run Django management commands."""
    django.setup()
    
    if len(os.sys.argv) > 1:
        command = os.sys.argv[1]
        
        if command == 'runserver':
            # Run development server
            execute_from_command_line(['manage.py', 'runserver', '0.0.0.0:8000'])
        elif command == 'migrate':
            # Run database migrations
            execute_from_command_line(['manage.py', 'migrate'])
        elif command == 'collectstatic':
            # Collect static files
            execute_from_command_line(['manage.py', 'collectstatic', '--noinput'])
        elif command == 'createsuperuser':
            # Create superuser
            execute_from_command_line(['manage.py', 'createsuperuser'])
        else:
            # Run any other Django management command
            execute_from_command_line(['manage.py'] + os.sys.argv[1:])
    else:
        print("Usage: python app.py [runserver|migrate|collectstatic|createsuperuser|<django_command>]")

if __name__ == '__main__':
    main()
