import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ml_affiliate import MercadoLivreAffiliateClient

PROFILE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "profile"))

RANDOM_LINK = "www.google.com"

SHORTENED_LINK_OUTSIDE_ML = "https://amzn.to/4cFOUMc"

SHORTENED_LINK_TO_SOCIAL = "https://meli.la/2Wai48R"

DIRECT_LINK_WITH_TRACKING = (
    "https://www.mercadolivre.com.br/escrivaninha-em-l-mesa-de-canto-lamina-com-preto"
    "-estilo-industrial-vintage-para-home-office-e-escritorio-mod-pier/p/MLB46473547"
    "?matt_event_ts=1777431248847&matt_d2id=1271b871-6a85-4d32-9abf-d1f6a7d20fe4"
    "&matt_tracing_id=1c48eba3-6e9d-4e5e-a11a-61ebb778f5ff"
    "#reco_backend=item_decorator&reco_client=home_affiliate-profile"
)

SOCIAL_PAGE_URL = (
    "https://www.mercadolivre.com.br/social/pcdofafa"
    "?matt_word=geovani&matt_tool=42117824&forceInApp=true"
    "&ref=BHPEaMd2lJ%2Bv862SnDbhY8ERrtdIpJ9H1Na3XI1v3DYf"
    "%2BHylWTnc3dF6QFXpoZ9wXsSABz2zvHUBSkkj8SHg%2Fu2ZX4yYuXi9RwBV0C7"
    "%2FZ6eNjOT%2Fv2nxYCEjoftuRdG%2F0dmVaHxeh8TwRyMNBuE%2FOf1D6Io"
    "%2FPYTYqsiyKxZd%2BZ9VAbINhBsDCuHo1LQlCeSM3HqBmg0%3D"
)


@pytest.fixture(scope="module")
def client():
    return MercadoLivreAffiliateClient(profile_dir=PROFILE_DIR)


class TestRandomLink:
    def test_returns_empty(self, client):
        result = client.link_converter(RANDOM_LINK)
        assert result == ""


class TestShortenedLinkOutsideML:
    def test_returns_empty(self, client):
        result = client.link_converter(SHORTENED_LINK_OUTSIDE_ML)
        assert result == ""


class TestShortenedLinkToSocialPage:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(SHORTENED_LINK_TO_SOCIAL)
        assert "meli.la" in result


class TestDirectLinkWithTracking:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(DIRECT_LINK_WITH_TRACKING)
        assert "meli.la" in result


class TestSocialPageDirect:
    def test_returns_affiliate_link(self, client):
        result = client.link_converter(SOCIAL_PAGE_URL)
        assert "meli.la" in result
