import os
import sys

import pytest
from dotenv import load_dotenv

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

from shopee_affiliate import ShopeeAffiliateClient

APP_ID = os.environ["SHOPEE_APP_ID"]
API_SECRET = os.environ["SHOPEE_API_SECRET"]

RANDOM_LINK = "https://www.google.com"

DIRECT_SHOPEE_LINK = (
    "https://shopee.com.br/Gabinete-Gamer-Mancer-CV710L-Mini-Tower-Lateral-de-Vidro"
    "-Preto-MCR-CV710L-BK-i.627750190.58206666858?gads_t_sig=gqRjZGVrxHCFomtpsTE0MjUxO"
    "nRzc19zZGtfa2V5omt20QABpGFsZ2_SAAAAZKNkZWvAomN0xEAAAAAMRvS3L9OTXdZ5FJNxILig8p7lQ7p"
    "NpXYtdZAbsM8MQrkGmzJ0eOQRwaQfuYgAF9FAqYvxRTQ9oVrOjPOJqmNpcGhlcnRleHTE1QAAAAypQUQ_oP"
    "iMG6Gzm-71K4MdPMRW6Zh8HmhIAQwQhhO1VfO0a6wy37hFFSInddJmILdwxIuMYIdV3YV65VyqUpfY4x1Q"
    "3ITH29pbXYRsDWORywsHViiBfljDDPWAjqcxoxdxmviscbVajIf4gcwJ9qfMN4opvMxDGIOUwFrjgiaeDlBV"
    "GFw3R8Ry73rWV0sMPkRrtLuY1NzhGGL6iVezJwMxjEoI30jXSJ4_TH3j9hkn2bx0zEgv2GGCWJoG50bcCXS"
    "hVJM7WEunN3P7n-C7c4fbNg&mmp_pid=an_18357780003&uls_trackid=55h5sq5500kn"
    "&utm_campaign=id_ZZf3s42ZGn&utm_content=joaocarrara----"
    "&utm_medium=affiliates&utm_source=an_18357780003&utm_term=etn18v9keq6w"
)

SHORTENED_SHOPEE_LINK = "https://s.shopee.com.br/30k5m9xrxo"

SHORTENED_LINK_OUTSIDE_SHOPEE = "https://amzn.to/4cFOUMc"


@pytest.fixture(scope="module")
def client():
    return ShopeeAffiliateClient(app_id=APP_ID, api_secret=API_SECRET)


class TestRandomLink:
    def test_returns_empty(self, client):
        result = client.link_converter(RANDOM_LINK)
        assert result == ""


class TestDirectShopeeLink:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_SHOPEE_LINK)
        assert result != ""
        assert "shopee" in result.lower()


class TestShortenedShopeeLink:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(SHORTENED_SHOPEE_LINK)
        assert result != ""
        assert "shopee" in result.lower()


class TestShortenedLinkOutsideShopee:
    def test_returns_empty(self, client):
        result = client.link_converter(SHORTENED_LINK_OUTSIDE_SHOPEE)
        assert result == ""
