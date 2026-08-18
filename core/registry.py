from __future__ import annotations

from connectors.base import BaseConnector
from connectors.olx.connector import OlxConnector
from connectors.standvirtual.connector import StandvirtualConnector

from models.connector_type import ConnectorType


class ConnectorRegistry:
    """
    Regista e disponibiliza todos os connectors.
    """

    def __init__(
        self,
    ) -> None:

        self._connectors: list[BaseConnector] = []

        self.register(
            StandvirtualConnector(),
        )

        self.register(
            OlxConnector(),
        )

    def register(
        self,
        connector: BaseConnector,
    ) -> None:

        self._connectors.append(
            connector,
        )

    def all(
        self,
    ) -> list[BaseConnector]:

        return list(
            self._connectors,
        )

    def by_type(
        self,
        connector_type: ConnectorType,
    ) -> list[BaseConnector]:

        return [

            connector

            for connector in self._connectors

            if connector.info.enabled
            and connector.info.connector_type == connector_type

        ]

    def names(self) -> list[str]:
        """Return the registered connector names (used in tests)."""
        return [c.info.name for c in self._connectors]