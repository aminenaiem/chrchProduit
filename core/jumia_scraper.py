import requests
from bs4 import BeautifulSoup
import time
import random
from urllib.parse import quote

def scrape_jumia_ma(query, max_pages=2):
    """
    Scrape Jumia.ma pour un produit donné.
    Retourne une liste de produits (format compatible avec views.py).
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
    }
    
    products = []
    base_url = "https://www.jumia.ma/catalog/?q={}&page={}#catalog-listing"
    
    for page in range(1, max_pages + 1):
        try:
            # Construire l'URL avec encodage
            url = base_url.format(quote(query), page)
            
            # Faire la requête avec un délai aléatoire pour éviter le blocage
            time.sleep(random.uniform(1, 3))
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            # Parser le HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Trouver tous les articles produits
            articles = soup.find_all('article', class_='prd')
            
            if not articles:
                break  # Plus de produits
                
            for article in articles:
                try:
                    # Nom du produit
                    name_elem = article.find('h3', class_='name')
                    name = name_elem.text.strip() if name_elem else "Nom inconnu"
                    
                    # Prix
                    price_elem = article.find('div', class_='prc')
                    price_text = price_elem.text.strip() if price_elem else "0"
                    # Nettoyer le prix (enlever "DH" et les espaces)
                    price_text = price_text.replace('DH', '').replace(' ', '').replace(',', '.').strip()
                    try:
                        price = float(price_text)
                    except:
                        price = 0.0
                    
                    # Image
                    img_elem = article.find('img', class_='img')
                    img_url = img_elem.get('data-src') or img_elem.get('src') if img_elem else ''
                    
                    # Lien du produit
                    link_elem = article.find('a', href=True)
                    product_url = "https://www.jumia.ma" + link_elem['href'] if link_elem else '#'
                    
                    # Source
                    source = "Jumia Maroc"
                    
                    products.append({
                        'name': name,
                        'price': price,
                        'image_url': img_url,
                        'source': source,
                        'product_url': product_url,
                    })
                except Exception as e:
                    print(f"Erreur sur un article : {e}")
                    continue
                    
        except Exception as e:
            print(f"Erreur sur la page {page} : {e}")
            continue
    
    # Trier par prix
    products.sort(key=lambda x: x['price'])
    return products