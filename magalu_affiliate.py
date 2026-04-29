import os
import re
from urllib.parse import urlparse


class MagaluAffiliateClient:
    PRODUCT_ID_PATTERNS = [
        r"/p/([A-Za-z0-9]+)/",
        r"/oferta/([A-Za-z0-9]+)/"
    ]
    VALID_DOMAINS = ["magazineluiza.com.br", "magazinevoce.com.br"]

    def __init__(self, store_name: str):
        self.store_name = store_name

    def _is_valid_domain(self, url: str) -> bool:
        return any(domain in url for domain in self.VALID_DOMAINS)

    def _extract_product_id(self, path: str) -> str | None:
        for pattern in self.PRODUCT_ID_PATTERNS:
            match = re.search(pattern, path)
            if match:
                return match.group(1)
        return None

    def _extract_category(self, path: str) -> tuple[str, str] | None:
        match = re.search(r"/([a-z]{2})/([a-z0-9]+)/?$", path)
        if not match:
            return None
        return match.group(1), match.group(2)

    def _extract_slug(self, path: str, host: str) -> str:
        parts = [part for part in path.split("/") if part]

        if "magazinevoce.com.br" in host:
            return parts[1]

        return parts[0]

    def link_converter(self, url: str) -> str:
        try:
            if not self._is_valid_domain(url):
                return ""

            parsed = urlparse(url)

            product_id = self._extract_product_id(parsed.path)
            if not product_id:
                return ""

            category = self._extract_category(parsed.path)
            if not category:
                return ""

            category_main, category_slug = category
            product_slug = self._extract_slug(parsed.path, parsed.netloc)

            return (
                f"https://www.magazinevoce.com.br/"
                f"{self.store_name}/"
                f"{product_slug}/p/{product_id}/"
                f"{category_main}/{category_slug}/"
            )
        except Exception:
            return ""


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    client = MagaluAffiliateClient(os.environ["MAGALU_STORE_NAME"])

    links = [
        "https://s.shopee.com.br/30k5m9xrxo",
        "google.com",
        "https://ofertou.ai/HQXa-Magalu",
        "https://www.magazineluiza.com.br/samsung-galaxy-s26-preto-5g-256gb-galaxy-ai-63-12gb-ram-cam-tripla-50-12-10mp-bateria-4300mah-dual-chip/divulgador/oferta/241149600/te/gs26/?promoter_id=2737518&partner_id=3440",
        "https://www.magazinevoce.com.br/magazinelocobaltar/monitor-gamer-aoc-gaming-32-qhd-180hz-va-05ms-hdmi-displayport/p/240419000/in/mlcd/?seller_id=magazineluiza"
    ]

    for link in links:
        print(client.link_converter(link))
