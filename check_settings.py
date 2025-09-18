import os
import sys
import django
from django.conf import settings

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'isaacsconsolidated_api.settings')
django.setup()

# Print settings
print("\n=== CURRENT SETTINGS ===")
print(f"DEBUG: {settings.DEBUG} (type: {type(settings.DEBUG)})")
print(f"ALLOWED_HOSTS: {settings.ALLOWED_HOSTS}")
print(f"DJANGO_DEBUG env: {os.getenv('DJANGO_DEBUG')}")
print("====================\n")
