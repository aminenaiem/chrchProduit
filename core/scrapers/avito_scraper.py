from bs4 import BeautifulSoup
from urllib.parse import quote
from .base_scraper import BaseScraper
from .utils import clean_price, safe_find

class AvitoScraper(BaseScraper):
    def __init__(self):
        super().__init__("Avito.ma", delay_range=(2, 4))
        self.base_url = "https://www.avito.ma"

    def search(self, query, max_pages=2):
        products = []
        search_url = f"{self.base_url}/fr/maroc/{quote(query)}"
        for page in range(1, max_pages + 1):
            url = f"{search_url}?o={page}" if page > 1 else search_url
            try:
                self._random_delay()
                response = self.session.get(url, timeout=15)
                soup = BeautifulSoup(response.text, 'html.parser')
                items = soup.select('div[class*="item"], div[class*="listing"]')
                if not items:
                    break
                for item in items:
                    try:
                        title = safe_find(item, 'a[class*="title"]')
                        price_text = safe_find(item, 'span[class*="price"]')
                        price = clean_price(price_text)
                        img = safe_find(item, 'img', attr='src')
                        link = safe_find(item, 'a', attr='href')
                        if link and not link.startswith('http'):
                            link = self.base_url + link
                        if title and price > 0:
                            products.append({
                                'name': title,
                                'price': price,
                                'image_url': img,
                                'source': self.name,
                                'product_url': link,
                            })
                    except Exception:
                        continue
            except Exception as e:
                print(f"Erreur Avito: {e}")
                continue
        return products