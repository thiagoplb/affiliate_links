import hashlib
import json
import os
import time

import requests
from urllib.parse import urlparse, urlunparse


class ShopeeAffiliateClient:
    ENDPOINT = "https://open-api.affiliate.shopee.com.br/graphql"
    VALID_DOMAINS = ["shopee.com.br"]
    SHORTENED_DOMAINS = ["s.shopee.com.br"]

    def __init__(self, app_id: str, api_secret: str):
        self.app_id = app_id
        self.api_secret = api_secret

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

    def _generate_signature(self, timestamp: str, payload: str) -> str:
        base_string = f"{self.app_id}{timestamp}{payload}{self.api_secret}"
        return hashlib.sha256(base_string.encode("utf-8")).hexdigest()

    def _generate_short_link(self, target_url: str, tracking_ids: list[str] = None) -> str:
        timestamp = str(int(time.time()))
        sub_ids = tracking_ids if tracking_ids else []
        sub_ids_str = json.dumps(sub_ids)

        query = {
            "query": f'mutation{{\n    generateShortLink(input:{{originUrl:"{target_url}",subIds:{sub_ids_str}}}){{shortLink\n    }}\n}}'
        }

        payload_str = json.dumps(query)
        signature = self._generate_signature(timestamp, payload_str)

        headers = {
            "Content-Type": "application/json",
            "Authorization": f"SHA256 Credential={self.app_id}, Timestamp={timestamp}, Signature={signature}"
        }

        response = requests.post(self.ENDPOINT, headers=headers, data=payload_str)
        response.raise_for_status()

        response_data = response.json()
        return response_data.get("data", {}).get("generateShortLink", {}).get("shortLink", "")

    def _strip_query_params(self, url: str) -> str:
        parsed = urlparse(url)
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, '', '', ''))

    def _resolve_to_valid_url(self, url: str) -> str:
        if self._is_valid_domain(url):
            return url

        resolved = self._resolve_url(url)

        if self._is_shortened(resolved):
            resolved = self._resolve_url(resolved)

        return resolved if self._is_valid_domain(resolved) else ""

    def link_converter(self, url: str, tracking_ids: list[str] = None) -> str:
        try:
            resolved_url = self._resolve_to_valid_url(url)
            if not resolved_url:
                return ""

            raw_url = self._strip_query_params(resolved_url)
            return self._generate_short_link(raw_url, tracking_ids)
        except Exception:
            return ""


if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()

    affiliate_url = "https://shopee.com.br/Adaptador-USB-Dualshock-para-PC-Conecte-at%C3%A9-2-Controles-PS2-PS1-Compat%C3%ADvel-com-Windows-Plug-and-Play-i.429531216.23794343109?gads_t_sig=gqRjZGVrxHCFomtpsTE0MjUxOnRzc19zZGtfa2V5omt20QABpGFsZ2_SAAAAZKNkZWvAomN0xEAAAAAMRvS3L9OTXdZ5FJNxILig8p7lQ7pNpXYtdZAbsM8MQrkGmzJ0eOQRwaQfuYgAF9FAqYvxRTQ9oVrOjPOJqmNpcGhlcnRleHTE8AAAAAxIDhv8ZglgIepCpHV-YmhtD0w8a_ubUN7tPaxAafRaGSz75V2alHO_jQLo89qt0NFi1-7PGLX9T5E6KG5IC-PTdzaHmkILxxrWx8kTdeiqet9aL9SPa7EX6GbLQUoGnMmmM07VACYXQg6NnyDCmACo10CyAX4pGKESBg93_foYWGib3b-tCro0Oo9rwjAlMrpJJYlY1sx0nr3wfhj4Cpc2Y35JVL_M7obcKOVr1pN6NeVr1Vjw5vD-dEEue0CSM-xgJ3L79xcCkA8_o0Rkva7gIM7yGED1gv2Od9TxoZx5GgG0XD1wMLram9lLUA&mmp_pid=an_18357780003&uls_trackid=55gqmjb20164&utm_campaign=id_0da74a5c4e410e23&utm_content=sohpie----&utm_medium=affiliates&utm_source=an_18357780003&utm_term=etdwjfi1xvo9"

    client = ShopeeAffiliateClient(
        app_id=os.environ["SHOPEE_APP_ID"],
        api_secret=os.environ["SHOPEE_API_SECRET"]
    )

    print(client.link_converter(affiliate_url))
