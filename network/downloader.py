from __future__ import annotations

import httpx

from config import HEADLESS, PLAYWRIGHT_TIMEOUT


class Downloader:
    """
    Cliente HTTP reutilizável para efetuar downloads.

    Centraliza toda a comunicação HTTP da aplicação.
    """

    DEFAULT_TIMEOUT = 30.0

    USER_AGENT = (
        "Mozilla/5.0 "
        "(Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/138.0 Safari/537.36"
    )

    def __init__(
        self,
    ) -> None:

        self.client = httpx.Client(

            timeout=self.DEFAULT_TIMEOUT,

            headers={

                "User-Agent": self.USER_AGENT,

                "Accept": (
                    "text/html,"
                    "application/xhtml+xml,"
                    "application/xml;q=0.9,"
                    "*/*;q=0.8"
                ),

                "Accept-Language": "pt-PT,pt;q=0.9",

                "Cache-Control": "no-cache",

            },

            follow_redirects=True,

        )
        # ---------------------------------------------------------
    # API Pública
    # ---------------------------------------------------------

    def get(
        self,
        url: str,
    ) -> str:
        """
        Efetua um pedido HTTP GET e devolve o HTML.

        Lança RuntimeError caso o download falhe.
        """

        try:

            response = self.client.get(
                url,
            )

            response.raise_for_status()

            return response.text

        except httpx.HTTPError as exc:

            # Alguns marketplaces como OLX bloqueiam scraping direto.
            # Tentar carregar com Playwright como fallback.
            from playwright.sync_api import sync_playwright

            try:
                with sync_playwright() as pw:
                    browser = pw.chromium.launch(headless=HEADLESS)
                    page = browser.new_page()
                    response = page.goto(url, wait_until="networkidle", timeout=PLAYWRIGHT_TIMEOUT)

                    if response is None or response.status >= 400:
                        raise RuntimeError(
                            f"Playwright failed to load '{url}' with status {response.status if response else 'none'}."
                        )

                    html = page.content()
                    browser.close()
                    return html
            except Exception as playwright_exc:
                raise RuntimeError(
                    f"Erro ao descarregar '{url}' via HTTP e Playwright."
                ) from playwright_exc

            raise RuntimeError(
                f"Erro ao descarregar '{url}'."
            ) from exc

    # ---------------------------------------------------------
    # Encerramento
    # ---------------------------------------------------------

    def close(
        self,
    ) -> None:
        """
        Fecha a sessão HTTP.
        """

        self.client.close()

    # ---------------------------------------------------------
    # Context Manager
    # ---------------------------------------------------------

    def __enter__(
        self,
    ) -> "Downloader":

        return self

    def __exit__(
        self,
        exc_type,
        exc,
        tb,
    ) -> None:

        self.close()    