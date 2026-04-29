import json
import os
import re
from typing import Dict, List, Optional, Union
from urllib.parse import urlparse, urlunparse

import requests
from dotenv import load_dotenv
from playwright.sync_api import sync_playwright

load_dotenv()


class AuthContextManager:
    AUTH_CONTEXT_FILE = "auth_context.json"
    LOGIN_URL = "https://www.mercadolivre.com.br/afiliados/linkbuilder"
    REQUIRED_COOKIES = {"ssid", "orguseridp", "orgnickp"}
    MAX_AUTH_RETRIES = 2

    def __init__(self, profile_dir: str):
        self._profile_dir: str = profile_dir
        self._credentials: Optional[Dict[str, str]] = self._load()

    @property
    def credentials(self) -> Optional[Dict[str, str]]:
        return self._credentials

    def _load(self) -> Optional[Dict[str, str]]:
        if not os.path.exists(self.AUTH_CONTEXT_FILE):
            return None
        with open(self.AUTH_CONTEXT_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    def _is_logged_in(self, context) -> bool:
        cookie_names: set[str] = {cookie["name"] for cookie in context.cookies()}
        return self.REQUIRED_COOKIES.issubset(cookie_names)

    def _extract_and_save(self):
        with sync_playwright() as pw:
            context = pw.chromium.launch_persistent_context(
                user_data_dir=self._profile_dir,
                channel="chrome",
                headless=False,
                no_viewport=True,
                slow_mo=200,
                args=["--disable-blink-features=AutomationControlled"],
            )
            try:
                page = context.new_page()
                page.goto(self.LOGIN_URL, wait_until="domcontentloaded")

                while not self._is_logged_in(context):
                    page.wait_for_timeout(2000)

                cookies: List[Dict] = context.cookies()
                cookie_string: str = "; ".join(
                    f"{c['name']}={c['value']}" for c in cookies
                )
                csrf_token: str = next(
                    (c["value"] for c in cookies if c["name"] == "_csrf"), ""
                )

                auth_data: Dict[str, str] = {
                    "csrf_token": csrf_token,
                    "cookie_string": cookie_string,
                }
                with open(self.AUTH_CONTEXT_FILE, "w", encoding="utf-8") as file:
                    json.dump(auth_data, file, indent=4, ensure_ascii=False)

            finally:
                context.close()

    def refresh(self):
        self._extract_and_save()
        self._credentials = self._load()

    def ensure(self):
        if not self._credentials:
            self.refresh()


class AffiliateLinkRequester:
    API_URL = "https://www.mercadolivre.com.br/affiliate-program/api/v2/affiliates/createLink"
    AFFILIATE_TAG = os.getenv("ML_TAG", "")

    def request(
        self, urls: List[str], auth_credentials: Dict[str, str]
    ) -> List[str]:
        headers: Dict[str, str] = {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
            "Referer": "https://www.mercadolivre.com.br/afiliados/linkbuilder",
            "Origin": "https://www.mercadolivre.com.br",
            "x-csrf-token": auth_credentials.get("csrf_token", ""),
            "Cookie": auth_credentials.get("cookie_string", ""),
        }
        payload: Dict = {"urls": urls, "tag": self.AFFILIATE_TAG}

        response = requests.post(
            self.API_URL, headers=headers, json=payload, timeout=10
        )
        response.raise_for_status()
        return [entry["short_url"] for entry in response.json()["urls"]]


class MercadoLivreAffiliateClient:
    VALID_DOMAINS: List[str] = ["mercadolivre.com.br"]
    SHORTENED_DOMAINS: List[str] = ["meli.la"]
    SOCIAL_PATH: str = "/social/"
    PRODUCT_LINK_PATTERN = re.compile(
        r'href="(https://www\.mercadolivre\.com\.br/[^"]*?/p/[^"]*)"'
    )

    def __init__(self, profile_dir: Optional[str] = None):
        self._profile_dir: str = profile_dir or os.path.join(os.getcwd(), "profile")
        os.makedirs(self._profile_dir, exist_ok=True)
        self._auth_manager = AuthContextManager(self._profile_dir)
        self._link_requester = AffiliateLinkRequester()

    def _resolve_url(self, url: str) -> str:
        response = requests.get(
            url,
            allow_redirects=True,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        return response.url

    def _is_valid_domain(self, url: str) -> bool:
        return any(domain in url for domain in self.VALID_DOMAINS)

    def _is_shortened(self, url: str) -> bool:
        return any(domain in url for domain in self.SHORTENED_DOMAINS)

    def _is_social_page(self, url: str) -> bool:
        return self.SOCIAL_PATH in url and self._is_valid_domain(url)

    def _strip_tracking_params(self, url: str) -> str:
        parsed = urlparse(url)
        return urlunparse((parsed.scheme, parsed.netloc, parsed.path, "", "", ""))

    def _extract_product_url_from_social(self, social_url: str) -> str:
        response = requests.get(
            social_url,
            timeout=10,
            headers={"User-Agent": "Mozilla/5.0"},
        )
        response.raise_for_status()
        match = self.PRODUCT_LINK_PATTERN.search(response.text)
        return match.group(1) if match else ""

    def _resolve_to_valid_url(self, url: str) -> str:
        if self._is_valid_domain(url) and not self._is_social_page(url):
            return url

        if not self._is_valid_domain(url):
            resolved: str = self._resolve_url(url)
            if self._is_shortened(resolved):
                resolved = self._resolve_url(resolved)
        else:
            resolved = url

        if not self._is_valid_domain(resolved):
            return ""

        if self._is_social_page(resolved):
            resolved = self._extract_product_url_from_social(resolved)
            if not resolved or not self._is_valid_domain(resolved):
                return ""

        return resolved

    def _resolve_and_clean(self, url: str) -> str:
        resolved: str = self._resolve_to_valid_url(url)
        if not resolved:
            return ""
        return self._strip_tracking_params(resolved)

    def _generate_affiliate_links(self, urls: List[str]) -> List[str]:
        self._auth_manager.ensure()
        return self._link_requester.request(urls, self._auth_manager.credentials)

    def _generate_with_auth_retry(self, urls: List[str]) -> List[str]:
        for attempt in range(self._auth_manager.MAX_AUTH_RETRIES):
            try:
                return self._generate_affiliate_links(urls)
            except requests.HTTPError as http_error:
                is_unauthorized = (
                    http_error.response is not None
                    and http_error.response.status_code == 401
                )
                is_last_attempt = attempt == self._auth_manager.MAX_AUTH_RETRIES - 1
                if not is_unauthorized or is_last_attempt:
                    raise
                self._auth_manager.refresh()
        return []

    def link_converter(self, urls: Union[str, List[str]]) -> Union[str, List[str]]:
        single_input: bool = isinstance(urls, str)
        url_list: List[str] = [urls] if single_input else urls

        results: List[str] = [""] * len(url_list)
        valid_indices: List[int] = []
        valid_urls: List[str] = []

        for index, url in enumerate(url_list):
            try:
                resolved: str = self._resolve_and_clean(url)
                if resolved:
                    valid_indices.append(index)
                    valid_urls.append(resolved)
            except Exception as error:
                print(f"[ML_AFFILIATE ERROR] {type(error).__name__}: {error}")

        if not valid_urls:
            return results[0] if single_input else results

        try:
            affiliate_links: List[str] = self._generate_with_auth_retry(valid_urls)
            for position, index in enumerate(valid_indices):
                results[index] = affiliate_links[position]
        except Exception as error:
            print(f"[ML_AFFILIATE ERROR] {type(error).__name__}: {error}")

        return results[0] if single_input else results


if __name__ == "__main__":
    client = MercadoLivreAffiliateClient()


    test_urls = "https://www.mercadolivre.com.br/smart-tv-40-hisense-40a4nv-full-hd-dled-dts-virtualx-vidaa/p/MLB50911983"

    print(client.link_converter(test_urls))
