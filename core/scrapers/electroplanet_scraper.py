from bs4 import BeautifulSoup
from urllib.parse import quote
from .base_scraper import BaseScraper
from .utils import clean_price, safe_find

class ElectroplanetScraper(BaseScraper):
    def __init__(self):
        super().__init__("Electroplanet", delay_range=(2, 4))
        self.base_url = "https://www.electroplanet.ma"

    def search(self, query, max_pages=2):
        products = []
        for page in range(1, max_pages + 1):
            url = f"{self.base_url}/catalogsearch/result/?q={quote(query)}&p={page}"
            try:
                self._random_delay()
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                articles = soup.select('.product-item, .item.product')
                if not articles:
                    break
                for article in articles:
                    try:
                        name = safe_find(article, '.product-item-link, .product-name a')
                        price_text = safe_find(article, '.price')
                        price = clean_price(price_text)
                        img = safe_find(article, 'img', attr='src')
                        link = safe_find(article, 'a', attr='href')
                        if link and not link.startswith('http'):
                            link = self.base_url + link
                        if name and price > 0:
                            products.append({
                                'name': name,
                                'price': price,
                                'image_url': img,
                                'source': self.name,
                                'product_url': link,
                            })
                    except Exception:
                        continue
            except Exception as e:
                print(f"Erreur Electroplanet: {e}")
                continue
        return products