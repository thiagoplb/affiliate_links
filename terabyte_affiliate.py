import os
import re


class TerabyteAffiliateClient:
    VALID_DOMAIN = "terabyteshop.com.br"
    PRODUCT_REGEX = re.compile(r"/produto/(\d+)/([^?#]+)")

    def __init__(self, tag: str):
        self.tag = tag

    def _is_valid_domain(self, url: str) -> bool:
        return self.VALID_DOMAIN in url

    def _extract_product(self, url: str) -> tuple[str, str] | None:
        match = self.PRODUCT_REGEX.search(url)
        return (match.group(1), match.group(2)) if match else None

    def _build_affiliate_url(self, product_id: str, slug: str) -> str:
        return f"https://www.terabyteshop.com.br/produto/{product_id}/{slug}?p={self.tag}"

    def link_converter(self, url: str) -> str:
        try:
            if not self._is_valid_domain(url):
                return ""

            product = self._extract_product(url)
            if not product:
                return ""

            product_id, slug = product
            return self._build_affiliate_url(product_id, slug)
        except Exception:
            return ""


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    client = TerabyteAffiliateClient(tag=os.environ["TERABYTE_TAG"])

    test_urls = [
        "https://www.terabyteshop.com.br/produto/29389/cadeira-de-escritorio-dr-office-work-pro-ajustavel-mesh-2d-reclinavel-cinza-dr-ch-wkpr2dg?p=188034&utm_source=telegram&utm_medium=affiliate&utm_campaign=bot_telegram&utm_content=suelen",
        "https://www.terabyteshop.com.br/produto/34699/placa-de-video-inno3d-nvidia-geforce-rtx-5070-twin-x2-oc-12gb-gddr7-dlss-ray-tracing-n50702-12d7x-195064n?p=680355",
        "https://www.terabyteshop.com.br/produto/37662/placa-mae-msi-b840m-gaming-wifi6e-chipset-b840-amd-am5-matx-ddr5?p=188034&utm_source=telegram&utm_medium=affiliate&utm_campaign=bot_telegram&utm_content=ueslei",
        "https://www.amazon.com.br/produto/qualquer-coisa",
    ]

    for url in test_urls:
        print(client.link_converter(url))
