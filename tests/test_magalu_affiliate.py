import os
import sys

import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from magalu_affiliate import MagaluAffiliateClient

STORE_NAME = os.environ["MAGALU_STORE_NAME"]

RANDOM_LINK = "https://www.google.com"

DIRECT_LINK_MAGAZINE_LUIZA = (
    "https://www.magazineluiza.com.br/samsung-galaxy-s26-preto-5g-256gb-galaxy-ai-63"
    "-12gb-ram-cam-tripla-50-12-10mp-bateria-4300mah-dual-chip/divulgador/oferta"
    "/241149600/te/gs26/?promoter_id=2737518&partner_id=3440"
)

DIRECT_LINK_MAGAZINE_VOCE = (
    "https://www.magazinevoce.com.br/magazinelocobaltar/monitor-gamer-aoc-gaming-32"
    "-qhd-180hz-va-05ms-hdmi-displayport/p/240419000/in/mlcd/"
    "?seller_id=magazineluiza"
)

SHORTENED_LINK_TO_MAGALU = "https://eioferta.com.br/3f310b-jer-Magalu"



@pytest.fixture(scope="module")
def client():
    return MagaluAffiliateClient(store_name=STORE_NAME)


class TestRandomLink:
    def test_returns_empty(self, client):
        result = client.link_converter(RANDOM_LINK)
        assert result == ""


class TestDirectLinkMagazineLuiza:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_LINK_MAGAZINE_LUIZA)
        expected = (
            f"https://www.magazinevoce.com.br/{STORE_NAME}/"
            f"samsung-galaxy-s26-preto-5g-256gb-galaxy-ai-63"
            f"-12gb-ram-cam-tripla-50-12-10mp-bateria-4300mah-dual-chip"
            f"/p/241149600/te/gs26/"
        )
        assert result == expected


class TestDirectLinkMagazineVoce:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_LINK_MAGAZINE_VOCE)
        expected = (
            f"https://www.magazinevoce.com.br/{STORE_NAME}/"
            f"monitor-gamer-aoc-gaming-32"
            f"-qhd-180hz-va-05ms-hdmi-displayport"
            f"/p/240419000/in/mlcd/"
        )
        assert result == expected


class TestShortenedLinkToMagalu:
    def test_returns_empty(self, client):
        result = client.link_converter(SHORTENED_LINK_TO_MAGALU)
        assert result == ""


