from bs4 import BeautifulSoup
from urllib.parse import quote
from .base_scraper import BaseScraper
from .utils import clean_price, safe_find

class JumiaScraper(BaseScraper):
    def __init__(self):
        super().__init__("Jumia.ma", delay_range=(1, 2))
        self.base_url = "https://www.jumia.ma"

    def search(self, query, max_pages=2):
        products = []
        for page in range(1, max_pages + 1):
            url = f"{self.base_url}/catalog/?q={quote(query)}&page={page}"
            try:
                self._random_delay()
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                articles = soup.select('article.prd')
                if not articles:
                    break
                for article in articles:
                    try:
                        name = safe_find(article, 'h3.name')
                        price_text = safe_find(article, 'div.prc')
                        price = clean_price(price_text)
                        img = safe_find(article, 'img', attr='data-src') or safe_find(article, 'img', attr='src')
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
                print(f"Erreur Jumia: {e}")
                continue
        return products