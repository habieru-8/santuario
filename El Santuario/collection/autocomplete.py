import requests

def translate_to_spanish(text):
    """Traduce texto a español usando API gratuita"""
    try:
        if text and len(text) > 0:
            # Usar API de traducción gratuita de MyMemory
            url = f"https://api.mymemory.translated.net/get?q={text[:500]}&langpair=en|es"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                return data['responseData']['translatedText']
    except:
        pass
    return text

def search_anime_info(title):
    """Busca información de anime en Jikan API (MyAnimeList)"""
    try:
        url = f"https://api.jikan.moe/v4/anime?q={title}&limit=1"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('data'):
                anime = data['data'][0]
                mal_id = anime.get('mal_id')
                episodes_info = get_anime_episodes(mal_id)
                
                return {
                    'title': anime.get('title'),
                    'episodes': anime.get('episodes', 0),
                    'episodes_info': episodes_info,
                    'image_url': anime['images']['jpg']['large_image_url'] if anime.get('images') else None,
                    'synopsis': translate_to_spanish(anime.get('synopsis', '')),
                    'score': anime.get('score'),
                    'streaming': get_anime_streaming(mal_id)
                }
    except:
        pass
    return None

def get_anime_episodes(mal_id):
    """Obtiene lista de episodios con títulos"""
    try:
        url = f"https://api.jikan.moe/v4/anime/{mal_id}/episodes"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            episodes = []
            for ep in data.get('data', []):
                episodes.append({
                    'number': ep.get('mal_id'),
                    'title': translate_to_spanish(ep.get('title', f"Episodio {ep.get('mal_id')}"))
                })
            return episodes
    except:
        pass
    return []

def get_anime_streaming(mal_id):
    """Obtiene sitios de streaming para anime"""
    try:
        url = f"https://api.jikan.moe/v4/anime/{mal_id}/streaming"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            sites = []
            for stream in data.get('data', []):
                sites.append({
                    'name': stream.get('name'),
                    'url': stream.get('url')
                })
            return sites
    except:
        pass
    return []

def search_movie_info(title):
    """Busca información de películas en OMDB API"""
    try:
        url = f"http://www.omdbapi.com/?t={title}&apikey=trilogy"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get('Response') == 'True':
                return {
                    'title': data.get('Title'),
                    'image_url': data.get('Poster') if data.get('Poster') != 'N/A' else None,
                    'synopsis': translate_to_spanish(data.get('Plot')),
                    'rating': float(data.get('imdbRating', 0)) if data.get('imdbRating') != 'N/A' else None,
                    'streaming': ['Netflix', 'Amazon Prime', 'Disney+']
                }
    except:
        pass
    return None

def autocomplete_item(item):
    """Autocompleta información del item según su tipo"""
    result = {
        'updated': False,
        'info': None,
        'streaming': []
    }
    
    if item.type == 'anime':
        info = search_anime_info(item.title)
        if info:
            if info.get('episodes'):
                item.total_chapters = info['episodes']
            if info.get('score'):
                item.rating = int(info['score'])
            if info.get('synopsis'):
                item.notes = info['synopsis'][:500]
            
            # Crear capítulos con títulos
            if info.get('episodes_info'):
                for ep_info in info['episodes_info']:
                    chapter, created = item.chapters.get_or_create(
                        number=ep_info['number'],
                        defaults={'title': ep_info['title']}
                    )
                    if not created and not chapter.title:
                        chapter.title = ep_info['title']
                        chapter.save()
            
            result['info'] = info
            result['streaming'] = info.get('streaming', [])
            result['updated'] = True
    
    elif item.type == 'movie':
        info = search_movie_info(item.title)
        if info:
            if info.get('rating'):
                item.rating = int(info['rating'])
            if info.get('synopsis'):
                item.notes = info['synopsis']
            result['info'] = info
            result['streaming'] = info.get('streaming', [])
            result['updated'] = True
    
    elif item.type == 'manga':
        try:
            url = f"https://api.jikan.moe/v4/manga?q={item.title}&limit=1"
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                if data.get('data'):
                    manga = data['data'][0]
                    if manga.get('chapters'):
                        item.total_chapters = manga['chapters']
                    if manga.get('score'):
                        item.rating = int(manga['score'])
                    if manga.get('synopsis'):
                        item.notes = translate_to_spanish(manga['synopsis'][:500])
                    result['updated'] = True
                    result['streaming'] = ['MangaDex', 'MangaPlus', 'Viz']
        except:
            pass
    
    if result['updated']:
        item.save()
    
    return result
