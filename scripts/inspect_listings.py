from pathlib import Path
from bs4 import BeautifulSoup
from connectors.standvirtual.parsers.search_parser import StandvirtualSearchParser

text=Path('data/debug/standvirtual_search.html').read_text(encoding='utf-8')
soup=BeautifulSoup(text,'lxml')
articles=soup.find_all('article')
parser=StandvirtualSearchParser()
print('articles',len(articles))
count=0
for i,a in enumerate(articles[:60]):
    listing=parser._parse_article(a)
    if listing:
        print(i, 'title->', listing.title)
        print('   brand:', listing.brand, ' model:', listing.model)
        count+=1
    else:
        print(i,'parsed None')
print('parsed count sample',count)
