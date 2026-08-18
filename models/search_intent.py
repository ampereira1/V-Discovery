from __future__ import annotations

from pydantic import BaseModel

from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters


class SearchIntent(BaseModel):
    """
    Representa a intenção interpretada pelo LLM.
    """

    domain: ConnectorType

    query: str

    filters: VehicleFilters