import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shrine.settings')
django.setup()

from django.contrib.auth.models import User

if not User.objects.filter(username='javiadmin').exists():
    User.objects.create_superuser('javiadmin', 'javiadmin@shrine.com', 'javiadmin123')
    print("Usuario javiadmin creado: javiadmin / javiadmin123")
else:
    print("El usuario javiadmin ya existe")
