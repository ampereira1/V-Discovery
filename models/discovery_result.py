from __future__ import annotations

from datetime import timedelta

from pydantic import BaseModel

from models.search_result import SearchResult


class DiscoveryResult(BaseModel):
    """
    Resultado agregado da execução do plano.
    """

    results: list[SearchResult]

    total_results: int

    execution_time: timedelta