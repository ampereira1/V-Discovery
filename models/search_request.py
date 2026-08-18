from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    """
    Pedido original efetuado pelo utilizador.
    """

    query: str

    created_at: datetime = Field(default_factory=datetime.now)