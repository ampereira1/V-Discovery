from pathlib import Path

from connectors.olx.parsers.search_parser import OlxSearchParser
from models.discovery_plan import DiscoveryPlan
from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters


def test_olx_search_parser_matches_ml_models() -> None:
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
