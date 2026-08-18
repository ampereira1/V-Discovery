from __future__ import annotations

import httpx


class HttpClient:
    """
    Cliente HTTP reutilizável para todos os Connectors.
    """

    def __init__(
        self,
        timeout: float = 30,
    ) -> None:

        self._client = httpx.Client(

            timeout=timeout,

            follow_redirects=True,

            headers={

                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/138.0.0.0 Safari/537.36"
                ),

                "Accept-Language": "pt-PT,pt;q=0.9",

            },

        )

    def get(
        self,
        url: str,
    ) -> str:

        response = self._client.get(url)

        response.raise_for_status()

        return response.text

    def close(self) -> None:

        self._client.close()