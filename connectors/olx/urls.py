from __future__ import annotations

import re
from urllib.parse import urlencode

from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters

from .filter_mapper import OlxFilterMapper


class OlxUrlBuilder:
    """Constrói URLs de pesquisa para o OLX Portugal."""

    BASE_URL = "https://www.olx.pt/carros-motos-e-barcos/carros/"

    def __init__(self) -> None:

        self.mapper = OlxFilterMapper()

    def build(
        self,
        plan: DiscoveryPlan,
    ) -> str:

        filters = plan.filters

        if not isinstance(filters, VehicleFilters):
            raise TypeError(
                "OlxConnector apenas suporta VehicleFilters."
            )

        params = self.mapper.to_query(filters, plan)
        path = self._build_path(plan)

        if path:
            url = f"{self.BASE_URL}{path}"
        else:
            url = self.BASE_URL

        if not params:
            return url

        return f"{url}?{urlencode(params)}"

    def _build_path(
        self,
        plan: DiscoveryPlan,
    ) -> str:

        filters = plan.filters

        if filters.brand and filters.model:
            return f"q-{self._slugify(filters.brand)}-{self._slugify(filters.model)}/"

        if plan.query:
            return f"q-{self._slugify(plan.query)}/"

        return ""

    def _slugify(
        self,
        value: str,
    ) -> str:

        normalized = value.lower()
        normalized = re.sub(r"[^a-z0-9\s-]", "", normalized)
        normalized = re.sub(r"[\s-]+", "-", normalized)
        return normalized.strip("-")
