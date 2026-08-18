from playwright.sync_api import sync_playwright

url = "https://www.olx.pt/autos-e-pecas/carros-vans-e-utilitarios/?q=BMW+X5"

with sync_playwright() as pw:
    browser = pw.chromium.launch(headless=True)
    page = browser.new_page()
    response = page.goto(url, wait_until="networkidle", timeout=60000)
    print("status", response.status if response else None)
    print("url", page.url)
    html = page.content()
    print("len", len(html))
    print(html[:1000].replace("\n", " "))
    browser.close()
