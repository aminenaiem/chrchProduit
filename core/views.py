import requests
from django.conf import settings
from django.shortcuts import render
from django.core.cache import cache
from .models import Product
from .scrapers import (
    JumiaScraper,
    AvitoScraper,
    ElectroplanetScraper,
    MarjaneScraper,
)
from .utils import filter_products

# Dictionnaire des pays
PAYS = {
    'fr': {'nom': 'France', 'hl': 'fr', 'gl': 'fr'},
    'be': {'nom': 'Belgique', 'hl': 'fr', 'gl': 'be'},
    'ch': {'nom': 'Suisse', 'hl': 'fr', 'gl': 'ch'},
    'ca': {'nom': 'Canada', 'hl': 'fr', 'gl': 'ca'},
    'ma': {'nom': 'Maroc', 'hl': 'fr', 'gl': 'ma', 'use_multi_scraper': True},
    'us': {'nom': 'États-Unis', 'hl': 'en', 'gl': 'us'},
    'gb': {'nom': 'Royaume-Uni', 'hl': 'en', 'gl': 'gb'},
    'de': {'nom': 'Allemagne', 'hl': 'de', 'gl': 'de'},
    'es': {'nom': 'Espagne', 'hl': 'es', 'gl': 'es'},
    'it': {'nom': 'Italie', 'hl': 'it', 'gl': 'it'},
    'pt': {'nom': 'Portugal', 'hl': 'pt', 'gl': 'pt'},
    'nl': {'nom': 'Pays-Bas', 'hl': 'nl', 'gl': 'nl'},
}

def search_maroc(query):
    """Recherche sur toutes les plateformes marocaines avec cache"""
    cache_key = f"maroc_{query}"
    all_products = cache.get(cache_key)

    if all_products is not None:
        return all_products

    all_products = []

    scrapers = [
        JumiaScraper(),
        AvitoScraper(),
        ElectroplanetScraper(),
        MarjaneScraper(),
    ]

    for scraper in scrapers:
        try:
            print(f"Recherche sur {scraper.name}...")
            products = scraper.search(query, max_pages=2)  # 2 pages pour plus de résultats
            all_products.extend(products)
            print(f"  → {len(products)} produits trouvés")
        except Exception as e:
            print(f"Erreur avec {scraper.name}: {e}")
            continue

    # Cache pour 1 heure
    cache.set(cache_key, all_products, 3600)
    return all_products

def home(request):
    pays_code = request.session.get('pays', 'fr')
    return render(request, 'core/home.html', {'pays': pays_code, 'pays_list': PAYS})

def search(request):
    query = request.GET.get('q', '')
    pays_code = request.GET.get('pays', 'fr')

    if not query:
        return render(request, 'core/search_results.html', {'error': 'Veuillez entrer un produit'})

    request.session['pays'] = pays_code
    pays_info = PAYS.get(pays_code, PAYS['fr'])
    pays_nom = pays_info['nom']

    products = []
    source_info = ""

    # CAS MAROC
    if pays_info.get('use_multi_scraper', False):
        products = search_maroc(query)
        source_info = " (Jumia, Avito, Electroplanet, Marjane)"

        if not products:
            return render(request, 'core/search_results.html', {
                'error': 'Aucun produit trouvé sur les plateformes marocaines. Essayez une autre recherche.',
                'query': query,
                'pays_nom': pays_nom
            })

    # AUTRES PAYS : SerpAPI
    else:
        api_key = settings.SERPAPI_API_KEY
        url = 'https://serpapi.com/search.json'

        # Ajout d'exclusions pour éviter les accessoires (optionnel)
        exclude_terms = ['cable', 'chargeur', 'coque', 'étui', 'film', 'protection']
        exclude_str = ' -' + ' -'.join(exclude_terms)
        full_query = query + exclude_str

        params = {
            'q': full_query,
            'tbm': 'shop',
            'location': pays_info['nom'],
            'hl': pays_info['hl'],
            'gl': pays_info['gl'],
            'api_key': api_key
        }

        try:
            response = requests.get(url, params=params, timeout=15)
            data = response.json()

            if 'error' in data:
                return render(request, 'core/search_results.html', {
                    'error': f"Erreur API : {data['error']}",
                    'query': query,
                    'pays_nom': pays_nom
                })

            if 'shopping_results' in data:
                for item in data['shopping_results']:
                    product = {
                        'name': item.get('title', ''),
                        'price': item.get('price', '').replace('€', '').replace(',', '.').strip(),
                        'image_url': item.get('thumbnail', ''),
                        'source': item.get('source', ''),
                        'product_url': item.get('link', ''),
                    }
                    try:
                        product['price'] = float(product['price'])
                    except (ValueError, TypeError):
                        product['price'] = 0.0
                    products.append(product)

                # Sauvegarde en base (optionnel)
                for p in products:
                    Product.objects.create(
                        query=query,
                        name=p['name'],
                        price=p['price'],
                        image_url=p['image_url'],
                        source=p['source'],
                        product_url=p['product_url']
                    )

        except Exception as e:
            return render(request, 'core/search_results.html', {
                'error': f'Erreur de connexion à l’API : {e}',
                'query': query,
                'pays_nom': pays_nom
            })

    # Application du filtre de pertinence
    original_count = len(products)
    products = filter_products(products, query)
    filtered_count = original_count - len(products)
    if filtered_count > 0:
        print(f"{filtered_count} produits non pertinents filtrés")

    # Tri par prix
    products.sort(key=lambda x: x['price'])

    if not products:
        return render(request, 'core/search_results.html', {
            'error': 'Aucun produit correspondant trouvé. Essayez une recherche plus précise.',
            'query': query,
            'pays_nom': pays_nom
        })

    return render(request, 'core/search_results.html', {
        'products': products,
        'query': query,
        'pays': pays_code,
        'pays_nom': pays_nom + source_info,
        'filtered_count': filtered_count,
    })