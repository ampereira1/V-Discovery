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

# Build URL and download raw HTML
url = connector.build_url(plan)
print('URL:', url)
html = connector.downloader.get(url)

# Save to file
with open('data/debug/latest_live_search.html', 'w', encoding='utf-8') as f:
    f.write(html)

# Parse articles and print titles/hrefs without applying filters
parser = connector.search_parser_impl
from bs4 import BeautifulSoup
soup = BeautifulSoup(html, 'lxml')
articles = soup.find_all('article')
print('Found articles:', len(articles))
for i, a in enumerate(articles[:30]):
    link = parser._link(a)
    title = parser._title(link) if link else None
    href = link.get('href') if link else None
    print(i, 'title->', title)
    print('   href:', href)
