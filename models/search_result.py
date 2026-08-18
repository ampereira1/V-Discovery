from __future__ import annotations

from pydantic import BaseModel

from models.vehicle_listing import VehicleListing


class SearchResult(BaseModel):
    """
    Resultado devolvido por um único connector.
    """

    connector: str

    listings: list[VehicleListing]

    total_found: int

    execution_time: float