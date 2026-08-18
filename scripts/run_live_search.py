from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters
from models.connector_type import ConnectorType
from connectors.standvirtual.connector import StandvirtualConnector

plan = DiscoveryPlan(
    domain=ConnectorType.MARKETPLACE,
    query='Mercedes class M',
    filters=VehicleFilters(brand='Mercedes', model='Class M', max_mileage=300000),
)

connector = StandvirtualConnector()

result = connector.search(plan)

print('Connector :', result.connector)
print('Encontrados :', result.total_found)
for listing in result.listings:
    print('-' * 60)
    print(listing.title)
    print(listing.price)
    print(listing.url)
