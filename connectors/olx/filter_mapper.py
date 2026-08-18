from __future__ import annotations

from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters


class OlxFilterMapper:
    """Converte VehicleFilters para os parâmetros utilizados pelo OLX."""

    def to_query(
        self,
        filters: VehicleFilters,
        plan: DiscoveryPlan,
    ) -> dict[str, str]:

        params: dict[str, str] = {}

        if filters.max_year is not None:
            params["search[filter_float_year:to]"] = str(filters.max_year)

        if filters.min_year is not None:
            params["search[filter_float_year:from]"] = str(filters.min_year)

        # OLX Portugal does not accept dynamic brand/model filters for this category,
        # so we only rely on the URL path search slug and supported year filters.

        if not params and plan.query:
            params["q"] = plan.query.strip()

        return params
