from pathlib import Path
from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters
from models.connector_type import ConnectorType
from connectors.standvirtual.connector import StandvirtualConnector

# Build a deterministic plan
plan = DiscoveryPlan(
    domain=ConnectorType.MARKETPLACE,
    query='Mercedes class M',
    filters=VehicleFilters(brand='Mercedes', model='Class M', max_mileage=300000),
)

connector = StandvirtualConnector()

# Monkeypatch downloader.get to return local debug files
search_html = Path('data/debug/standvirtual_search.html').read_text(encoding='utf-8')
detail_html = Path('data/debug/standvirtual_detail.html').read_text(encoding='utf-8')

def local_get(url: str) -> str:
    # Use search HTML for listing pages, detail HTML for anuncio pages
    if 'anuncio' in url or '/anuncio/' in url:
        return detail_html
    return search_html

connector.downloader.get = local_get

result = connector.search(plan)

print('Connector :', result.connector)
print('Encontrados :', result.total_found)
for listing in result.listings:
    print('-' * 60)
    print(listing.title)
    print(listing.price)
    print(listing.url)
