import os
import re

import requests


class AmazonAffiliateClient:
    ASIN_REGEX = re.compile(r"/(?:dp|gp/product)/([A-Z0-9]{10})")
    VALID_DOMAINS = ["amazon.com.br"]
    SHORTENED_DOMAINS = ["amzn.to"]

    def __init__(self, tag: str):
        self.tag = tag

    def _resolve_url(self, url: str) -> str:
        response = requests.get(
            url,
            allow_redirects=True,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"}
        )
        response.raise_for_status()
        return response.url

    def _is_valid_domain(self, url: str) -> bool:
        return any(domain in url for domain in self.VALID_DOMAINS)

    def _is_shortened(self, url: str) -> bool:
        return any(domain in url for domain in self.SHORTENED_DOMAINS)

    def _extract_asin(self, url: str) -> str | None:
        match = self.ASIN_REGEX.search(url)
        return match.group(1) if match else None

    def _build_affiliate_url(self, asin: str) -> str:
        return f"https://www.amazon.com.br/dp/{asin}/?tag={self.tag}"

    def _resolve_to_valid_url(self, url: str) -> str:
        if self._is_valid_domain(url):
            return url

        resolved = self._resolve_url(url)

        if self._is_shortened(resolved):
            resolved = self._resolve_url(resolved)

        return resolved if self._is_valid_domain(resolved) else ""

    def link_converter(self, url: str) -> str:
        try:
            resolved_url = self._resolve_to_valid_url(url)
            if not resolved_url:
                return ""

            asin = self._extract_asin(resolved_url)
            if not asin:
                return ""

            return self._build_affiliate_url(asin)
        except Exception:
            return ""


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    client = AmazonAffiliateClient(tag=os.environ["AMAZON_TAG"])

    test_url = "https://www.amazon.com.br/Headset-Gamer-Redragon-Preto-H510-LT/dp/B0F1C3MRMF/?_encoding=UTF8&pd_rd_w=mjvwb&content-id=amzn1.sym.19eb8d98-6af2-40c1-8b24-e3a31f2518e5%3Aamzn1.symc.5a16118f-86f0-44cd-8e3e-6c5f82df43d0&pf_rd_p=19eb8d98-6af2-40c1-8b24-e3a31f2518e5&pf_rd_r=PZ0A4D33QW9QB86SWHNS&pd_rd_wg=cJirl&pd_rd_r=6270a7f5-92b1-4404-ad78-1fb314bed852"

    print(client.link_converter(test_url))
