from urllib.parse import parse_qs, urlparse

from models.connector_type import ConnectorType
from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters

from connectors.olx.urls import OlxUrlBuilder


def test_olx_url_builder_generates_brand_model_path() -> None:
    builder = OlxUrlBuilder()

    plan = DiscoveryPlan(
        domain=ConnectorType.MARKETPLACE,
        query="",
        filters=VehicleFilters(
            brand="BMW",
            model="X5",
            max_year=2007,
        ),
    )

    url = builder.build(plan)
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert url.startswith("https://www.olx.pt/carros-motos-e-barcos/carros/q-bmw-x5/")
    assert "search[filter_enum_brand][0]" not in params
    assert "search[filter_enum_modelo][0]" not in params
    assert params["search[filter_float_year:to]"] == ["2007"]


def test_olx_url_builder_ignores_unsupported_mileage_filters() -> None:
    builder = OlxUrlBuilder()

    plan = DiscoveryPlan(
        domain=ConnectorType.MARKETPLACE,
        query="",
        filters=VehicleFilters(
            brand="BMW",
            model="X5",
            max_mileage=100000,
        ),
    )

    url = builder.build(plan)
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert "search[filter_float_mileage:to]" not in params
    assert "search[filter_float_mileage:from]" not in params
    assert "search[filter_enum_brand][0]" not in params
    assert "search[filter_enum_modelo][0]" not in params
