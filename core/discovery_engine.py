from __future__ import annotations

from datetime import timedelta
from time import perf_counter

from ai.interpreter import PromptInterpreter

from core.discovery_planner import DiscoveryPlanner
from core.registry import ConnectorRegistry

from models.search_request import SearchRequest
from models.discovery_result import DiscoveryResult
from models.search_result import SearchResult


class DiscoveryEngine:
    """
    Motor principal do V-Discovery.

    Executes the interpreted plan across all registered connectors of the
    requested type and returns an aggregated DiscoveryResult.
    """

    def __init__(
        self,
    ) -> None:

        self.interpreter = PromptInterpreter()

        self.planner = DiscoveryPlanner()

        self.registry = ConnectorRegistry()

    def search(
        self,
        request: SearchRequest,
    ) -> DiscoveryResult:

        intent = self.interpreter.interpret(request)

        plan = self.planner.build(intent)

        connectors = self.registry.by_type(plan.domain)

        if not connectors:
            raise RuntimeError(f"Nenhum connector disponível para '{plan.domain}'.")

        results: list[SearchResult] = []

        start = perf_counter()

        for connector in connectors:
            try:
                result = connector.search(plan)
            except Exception as exc:
                print(
                    f"[V-Discovery] Connector {connector.info.name} falhou: {exc}"
                )
                continue

            results.append(result)

        execution_time = timedelta(seconds=(perf_counter() - start))

        return DiscoveryResult(
            results=results,
            total_results=sum(len(r.listings) for r in results),
            execution_time=execution_time,
        )
