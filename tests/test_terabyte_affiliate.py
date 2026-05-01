import os
import sys

import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from terabyte_affiliate import TerabyteAffiliateClient

TAG = os.environ["TERABYTE_TAG"]

RANDOM_LINK = "https://www.google.com"

DIRECT_TERABYTE_LINK = (
    "https://www.terabyteshop.com.br/produto/34699/"
    "placa-de-video-inno3d-nvidia-geforce-rtx-5070-twin-x2-oc-12gb-gddr7-dlss-ray-tracing-n50702-12d7x-195064n"
)

TERABYTE_LINK_WITH_FOREIGN_AFFILIATE = (
    "https://www.terabyteshop.com.br/produto/29389/"
    "cadeira-de-escritorio-dr-office-work-pro-ajustavel-mesh-2d-reclinavel-cinza-dr-ch-wkpr2dg"
    "?p=188034&utm_source=telegram&utm_medium=affiliate&utm_campaign=bot_telegram&utm_content=suelen"
)

LINK_OUTSIDE_TERABYTE = "https://www.amazon.com.br/dp/B0FXRQ2LMW/"


@pytest.fixture(scope="module")
def client():
    return TerabyteAffiliateClient(tag=TAG)


class TestRandomLink:
    def test_returns_empty(self, client):
        result = client.link_converter(RANDOM_LINK)
        assert result == ""


class TestDirectTerabyteLink:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_TERABYTE_LINK)
        expected = (
            f"https://www.terabyteshop.com.br/produto/34699/"
            f"placa-de-video-inno3d-nvidia-geforce-rtx-5070-twin-x2-oc-12gb-gddr7-dlss-ray-tracing-n50702-12d7x-195064n"
            f"?p={TAG}"
        )
        assert result == expected


class TestTerabyteLinkWithForeignAffiliate:
    def test_replaces_with_own_tag(self, client):
        result = client.link_converter(TERABYTE_LINK_WITH_FOREIGN_AFFILIATE)
        expected = (
            f"https://www.terabyteshop.com.br/produto/29389/"
            f"cadeira-de-escritorio-dr-office-work-pro-ajustavel-mesh-2d-reclinavel-cinza-dr-ch-wkpr2dg"
            f"?p={TAG}"
        )
        assert result == expected


class TestLinkOutsideTerabyte:
    def test_returns_empty(self, client):
        result = client.link_converter(LINK_OUTSIDE_TERABYTE)
        assert result == ""
