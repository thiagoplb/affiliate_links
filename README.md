# AfilliateCode

Python toolkit that converts Brazilian e-commerce product links into affiliate links through a unified interface. Supports Amazon, Magazine Luiza, Mercado Livre, Shopee, and Terabyte.

## Supported Platforms

| Platform | Class | File |
|---|---|---|
| Amazon BR | `AmazonAffiliateClient` | `amazon_affiliate.py` |
| Magazine Luiza | `MagaluAffiliateClient` | `magalu_affiliate.py` |
| Mercado Livre | `MercadoLivreAffiliateClient` | `ml_affiliate.py` |
| Shopee BR | `ShopeeAffiliateClient` | `shopee_affiliate.py` |
| Terabyte | `TerabyteAffiliateClient` | `terabyte_affiliate.py` |

Each client exposes a `link_converter(url)` method that returns the affiliate link, or `""` if the URL is invalid or unrelated to the platform.

## Requirements

- Python 3.10+
- Google Chrome installed (required by Mercado Livre's Playwright automation)

## Installation

```bash
pip install -r requirements.txt
playwright install chrome
```

## Configuration

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

```env
AMAZON_TAG=your-tag
MAGALU_STORE_NAME=your-store-name
SHOPEE_APP_ID=your-app-id
SHOPEE_API_SECRET=your-api-secret
ML_TAG=your-ml-tag
TERABYTE_TAG=your-6-digit-tag
```

### Where to find each credential

- **AMAZON_TAG** — Your Amazon Associates tracking ID (e.g. `yourname-20`)
- **MAGALU_STORE_NAME** — Your Magazine Você store slug found in your affiliate dashboard URL
- **SHOPEE_APP_ID / SHOPEE_API_SECRET** — Generated in the [Shopee Affiliate Open Platform](https://affiliate.shopee.com.br/)
- **ML_TAG** — Your Mercado Livre affiliate username/tag, found in your affiliate dashboard
- **TERABYTE_TAG** — Your 6-digit Terabyte affiliate ID, found in your affiliate dashboard

## Mercado Livre — First-time Setup

Mercado Livre uses session cookies to authenticate API requests. On the first run (or when the session expires), the client automatically opens a Chrome browser window via Playwright and waits for you to log in manually.

**Steps:**

1. Run any script that uses `MercadoLivreAffiliateClient`
2. A Chrome window will open pointing to the Mercado Livre affiliate dashboard
3. Log in with your Mercado Livre account
4. Once logged in, the browser detects the session and saves the credentials to `auth_context.json`
5. The browser closes automatically and the link is generated

On subsequent runs, the saved credentials are reused. If the session expires and the API returns a 401, the browser will open again automatically for re-authentication (up to 2 retries).

> `auth_context.json` contains sensitive session data and is excluded from version control via `.gitignore`.

## Usage

```python
from dotenv import load_dotenv
import os

load_dotenv()

# Amazon
from amazon_affiliate import AmazonAffiliateClient
amazon = AmazonAffiliateClient(tag=os.environ["AMAZON_TAG"])
print(amazon.link_converter("https://www.amazon.com.br/dp/B09G9HD6PD"))

# Magazine Luiza
from magalu_affiliate import MagaluAffiliateClient
magalu = MagaluAffiliateClient(store_name=os.environ["MAGALU_STORE_NAME"])
print(magalu.link_converter("https://www.magazineluiza.com.br/..."))

# Mercado Livre (single link)
from ml_affiliate import MercadoLivreAffiliateClient
ml = MercadoLivreAffiliateClient()
print(ml.link_converter("https://www.mercadolivre.com.br/..."))

# Mercado Livre (multiple links in one request)
results = ml.link_converter([
    "https://www.mercadolivre.com.br/...",
    "https://www.mercadolivre.com.br/...",
])
print(results)

# Shopee
from shopee_affiliate import ShopeeAffiliateClient
shopee = ShopeeAffiliateClient(
    app_id=os.environ["SHOPEE_APP_ID"],
    api_secret=os.environ["SHOPEE_API_SECRET"]
)
print(shopee.link_converter("https://shopee.com.br/..."))

# Terabyte
from terabyte_affiliate import TerabyteAffiliateClient
terabyte = TerabyteAffiliateClient(tag=os.environ["TERABYTE_TAG"])
print(terabyte.link_converter("https://www.terabyteshop.com.br/produto/34699/..."))
```

## Running Tests

```bash
pytest
```

> Tests make real HTTP requests and require valid credentials in `.env`.

## License

MIT
