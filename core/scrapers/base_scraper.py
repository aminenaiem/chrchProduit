from abc import ABC, abstractmethod
import requests
import random
import time

class BaseScraper(ABC):
    def __init__(self, name, delay_range=(1, 3)):
        self.name = name
        self.delay_range = delay_range
        self.session = self._create_session()

    def _create_session(self):
        session = requests.Session()
        session.headers.update({
            'User-Agent': random.choice([
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36'
            ]),
            'Accept-Language': 'fr-FR,fr;q=0.9,en;q=0.8',
        })
        return session

    def _random_delay(self):
        time.sleep(random.uniform(*self.delay_range))

    @abstractmethod
    def search(self, query, max_pages=2):
        pass