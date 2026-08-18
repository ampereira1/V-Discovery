from __future__ import annotations

from time import perf_counter

from core.registry import ConnectorRegistry

from models.discovery_plan import DiscoveryPlan
from models.discovery_result import DiscoveryResult
from models.search_result import SearchResult


class Engine:
    """
    Executa um DiscoveryPlan.
    """

    def __init__(
        self,
        registry: ConnectorRegistry,
    ) -> None:

        self.registry = registry

    def execute(
        self,
        plan: DiscoveryPlan,
    ) -> DiscoveryResult:

        start = perf_counter()

        results: list[SearchResult] = []

        for connector_info in plan.connectors:

            connector_instance = self.registry.get(
                connector_info.name
            )

            result = connector_instance.execute(plan)

            results.append(result)

        execution_time = perf_counter() - start

        return DiscoveryResult(

            results=results,

            total_results=sum(
                len(result.listings)
                for result in results
            ),

            execution_time=execution_time,

        )