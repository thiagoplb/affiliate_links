import os
import sys

import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from amazon_affiliate import AmazonAffiliateClient

TAG = os.environ["AMAZON_TAG"]

RANDOM_LINK = "https://www.google.com"

DIRECT_AMAZON_LINK = "https://www.amazon.com.br/dp/B0FXRQ2LMW/?tag=sophiesa-20"

SHORTENED_LINK_TO_AMAZON = "https://amzn.to/4u8LM1k"

SHORTENED_LINK_OUTSIDE_AMAZON = "https://s.shopee.com.br/30k5m9xrxo"


@pytest.fixture(scope="module")
def client():
    return AmazonAffiliateClient(tag=TAG)


class TestRandomLink:
    def test_returns_empty(self, client):
        result = client.link_converter(RANDOM_LINK)
        assert result == ""


class TestDirectAmazonLink:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_AMAZON_LINK)
        assert result == f"https://www.amazon.com.br/dp/B0FXRQ2LMW/?tag={TAG}"


class TestShortenedLinkToAmazon:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(SHORTENED_LINK_TO_AMAZON)
        assert result != ""
        assert "amazon.com.br" in result
        assert TAG in result


class TestShortenedLinkOutsideAmazon:
    def test_returns_empty(self, client):
        result = client.link_converter(SHORTENED_LINK_OUTSIDE_AMAZON)
        assert result == ""
