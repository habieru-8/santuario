import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shrine.settings')
django.setup()

from django.contrib.auth.models import User
from collection.models import Site

# Crear admin
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@shrine.com', 'admin123')
    print("Usuario admin creado: admin / admin123")

# Sitios de ejemplo
sites_data = [
    {'name': 'Crunchyroll', 'url': 'https://www.crunchyroll.com', 'type': 'anime', 'description': 'Streaming legal de anime'},
    {'name': 'MyAnimeList', 'url': 'https://myanimelist.net', 'type': 'anime', 'description': 'Base de datos de anime'},
    {'name': 'MangaDex', 'url': 'https://mangadex.org', 'type': 'manga', 'description': 'Lector de manga online'},
    {'name': 'IMDb', 'url': 'https://www.imdb.com', 'type': 'movie', 'description': 'Base de datos de peliculas'},
]

for data in sites_data:
    Site.objects.get_or_create(name=data['name'], defaults=data)

print(f"{len(sites_data)} sitios agregados")
print("Accede en: http://127.0.0.1:8002")
