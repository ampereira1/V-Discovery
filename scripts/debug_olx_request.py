from urllib.parse import quote_plus
import httpx

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'pt-PT,pt;q=0.9',
    'Cache-Control': 'no-cache',
    'Pragma': 'no-cache',
}

urls = [
    'https://www.olx.pt/',
    'https://www.olx.pt/autos-e-pecas/carros-vans-e-utilitarios/',
    'https://www.olx.pt/autos-e-pecas/carros-vans-e-utilitarios/?q=' + quote_plus('Mercedes ML'),
    'https://www.olx.pt/autos-e-pecas/carros-vans-e-utilitarios/?q=' + quote_plus('Mercedes class M'),
    'https://www.olx.pt/ajuda/contactar',
]

with httpx.Client(headers=headers, follow_redirects=True, timeout=30.0) as client:
    for url in urls:
        print('URL:', url)
        try:
            r = client.get(url)
            print(' status', r.status_code)
            print(' headers:', {k: v for k, v in r.headers.items() if k.lower() in ['content-type', 'server', 'via', 'x-cache', 'x-amz-cf-id', 'strict-transport-security']})
            print(' text snippet:', r.text[:600].replace('\n', ' ')[:600])
        except Exception as exc:
            print(' exception', type(exc).__name__, exc)
        print('---')
