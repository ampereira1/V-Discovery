from models.discovery_plan import DiscoveryPlan
from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters
from connectors.olx.connector import OlxConnector

plan = DiscoveryPlan(
    domain=ConnectorType.MARKETPLACE,
    query="mercedes ml, menos de 300000km, nacional",
    filters=VehicleFilters(
        brand="Mercedes",
        model="ML",
        max_mileage=300000,
        national=True,
    ),
)

connector = OlxConnector()
print("OLX URL:", connector.build_url(plan))

try:
    result = connector.search(plan)
    print("Listings:", len(result.listings))
    for listing in result.listings[:10]:
        print(listing.title, listing.url)
except Exception as exc:
    print("ERROR", type(exc).__name__, exc)
