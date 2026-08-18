from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class BaseListing(BaseModel):
    """
    Modelo base para qualquer anúncio encontrado pelo V-Discovery.
    """

    source: str

    external_id: str

    title: str

    url: HttpUrl

    price: float | None = None

    currency: str = "EUR"

    location: str | None = None

    description: str | None = None

    image_url: HttpUrl | None = None

    created_at: datetime | None = None

    scraped_at: datetime = Field(default_factory=datetime.now)