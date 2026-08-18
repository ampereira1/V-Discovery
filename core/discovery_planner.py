from __future__ import annotations

from models.discovery_plan import DiscoveryPlan
from models.search_intent import SearchIntent


class DiscoveryPlanner:
    """
    Constrói o plano de execução de uma pesquisa.
    """

    def build(
        self,
        intent: SearchIntent,
    ) -> DiscoveryPlan:

        return DiscoveryPlan(

            domain=intent.domain,

            query=intent.query,

            filters=intent.filters,

        )