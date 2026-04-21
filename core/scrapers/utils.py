import re

def clean_price(price_text):
    if not price_text:
        return 0.0
    price_text = price_text.replace('DH', '').replace('dh', '').replace('€', '').replace('$', '')
    price_text = price_text.replace(' ', '').replace(',', '.').strip()
    price_text = re.sub(r'[^\d.]', '', price_text)
    try:
        return float(price_text)
    except ValueError:
        return 0.0

def safe_find(element, selector, attr=None, default=""):
    if not element:
        return default
    found = element.select_one(selector)
    if not found:
        return default
    if attr:
        return found.get(attr, default)
    return found.get_text(strip=True)