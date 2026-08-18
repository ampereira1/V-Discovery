from pathlib import Path

from connectors.olx.parsers.search_parser import OlxSearchParser
from models.discovery_plan import DiscoveryPlan
from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters


def test_olx_search_parser_detects_listing_urls() -> None:
    html = Path("data/debug/olx_search.html").read_text(encoding="utf-8")

    parser = OlxSearchParser()

    plan = DiscoveryPlan(
        domain=ConnectorType.MARKETPLACE,
        query="Mercedes class M",
        filters=VehicleFilters(
            brand="Mercedes",
            model="Class M",
        ),
    )

    listings = parser.parse(html, plan)

    assert len(listings) == 2
    assert any("Mercedes ML" in listing.title for listing in listings)
    assert any("Mercedes Classe M" in listing.title for listing in listings)
    assert all(listing.source == "OLX" for listing in listings)


def test_olx_search_parser_extracts_ld_json_listings() -> None:
    html = '''
    <html>
      <head>
        <script type="application/ld+json">
        [
          {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": "Mercedes ML 320 CDI",
            "price": 19900,
            "priceCurrency": "EUR",
            "url": "https://www.olx.pt/d/anuncio/mercedes-ml-320-cdi-IDabcd.html",
            "image": ["https://cdn.example.com/olx1.jpg"],
            "areaServed": {"@type": "City", "name": "Lisboa"}
          },
          {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": "Fake listing",
            "price": 15000,
            "priceCurrency": "EUR",
            "url": "https://www.standvirtual.com/carros/anuncio/fake-ID123.html",
            "image": ["https://cdn.example.com/fake.jpg"],
            "areaServed": {"@type": "City", "name": "Porto"}
          }
        ]
        </script>
      </head>
      <body></body>
    </html>
    '''

    parser = OlxSearchParser()

    plan = DiscoveryPlan(
        domain=ConnectorType.MARKETPLACE,
        query="Mercedes ML",
        filters=VehicleFilters(
            brand="Mercedes",
            model="ML",
        ),
    )

    listings = parser.parse(html, plan)

    assert len(listings) == 1
    assert listings[0].title == "Mercedes ML 320 CDI"
    assert listings[0].currency == "EUR"
    assert listings[0].location == "Lisboa"
    assert str(listings[0].url) == "https://www.olx.pt/d/anuncio/mercedes-ml-320-cdi-IDabcd.html"
    assert str(listings[0].image_url) == "https://cdn.example.com/olx1.jpg"
    assert listings[0].external_id == "abcd"
    assert listings[0].source == "OLX"
