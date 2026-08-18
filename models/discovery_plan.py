from __future__ import annotations

from pydantic import BaseModel

from models.connector_type import ConnectorType
from models.filters.vehicle_filter import VehicleFilters


class DiscoveryPlan(BaseModel):
    """
    Plano de execução de uma pesquisa.
    """

    domain: ConnectorType

    query: str

    filters: VehicleFilters