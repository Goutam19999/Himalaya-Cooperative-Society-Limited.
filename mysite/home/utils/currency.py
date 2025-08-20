import requests

API_KEY = '91406c806efc7ee193f5cc3f'
BASE_URL = f'https://v6.exchangerate-api.com/v6/{API_KEY}'

def get_supported_currencies():
    try:
        resp = requests.get(f'{BASE_URL}/codes')
        data = resp.json()
        if data['result'] == 'success':
            return data['supported_codes']  # list of [code, name]
        else:
            return []
    except Exception as e:
        print("Error fetching supported currencies:", e)
        return []

def convert_npr_to(amount, target_currency='USD'):
    try:
        resp = requests.get(f'{BASE_URL}/latest/NPR')
        data = resp.json()
        if data['result'] == 'success':
            rate = data['conversion_rates'].get(target_currency)
            if rate:
                return round(amount * rate, 2)
        return None
    except Exception as e:
        print("Error in conversion:", e)
        return None

def country_code_to_emoji(country_code):
    # Converts ISO 2-letter country code to emoji flag
    OFFSET = 127397
    return ''.join(chr(ord(c) + OFFSET) for c in country_code.upper())

# Handle special cases where emoji flags don't exist or currency is union-based
FLAG_OVERRIDES = {
    'EUR': '🇪🇺',
    'XAU': '🥇',  # Gold as an example
    # add more if needed
}
