from __future__ import annotations

from abc import ABC, abstractmethod

from models.connector_info import ConnectorInfo
from models.discovery_plan import DiscoveryPlan
from models.search_result import SearchResult


class BaseConnector(ABC):
    """
    Classe base para todos os Connectors do V-Discovery.
    """

    @property
    @abstractmethod
    def info(self) -> ConnectorInfo:
        """
        Informação do connector.
        """
        raise NotImplementedError

    @property
    def supports_parallel_execution(self) -> bool:
        """
        Indica se o connector suporta execução paralela.
        """

        return True

    @abstractmethod
    def search(
        self,
        plan: DiscoveryPlan,
    ) -> SearchResult:
        """
        Executa uma pesquisa.
        """

        raise NotImplementedError