from __future__ import annotations

from connectors.marketplace.marketplace_connector import (
    MarketplaceConnector,
)

from .parsers.search_parser import (
    StandvirtualSearchParser,
)

from .parsers.detail_parser import (
    StandvirtualDetailParser,
)

from .urls import (
    StandvirtualUrlBuilder,
)

from models.connector_info import ConnectorInfo
from models.connector_type import ConnectorType
from models.discovery_plan import DiscoveryPlan
from models.vehicle_listing import VehicleListing


class StandvirtualConnector(MarketplaceConnector):
    """
    Connector do Standvirtual.
    """

    def __init__(
        self,
    ) -> None:

        super().__init__()

        self.url_builder = StandvirtualUrlBuilder()

        self.search_parser_impl = StandvirtualSearchParser()

        self.detail_parser_impl = StandvirtualDetailParser()

    # ---------------------------------------------------------
    # Informação
    # ---------------------------------------------------------

    @property
    def info(
        self,
    ) -> ConnectorInfo:

        return ConnectorInfo(

            name="Standvirtual",

            connector_type=ConnectorType.MARKETPLACE,

            enabled=True,

        )

    # ---------------------------------------------------------
    # URL Builder
    # ---------------------------------------------------------

    def build_url(
        self,
        plan: DiscoveryPlan,
    ) -> str:

        return self.url_builder.build(
            plan,
        )

    # ---------------------------------------------------------
    # Parser da pesquisa
    # ---------------------------------------------------------

    def search_parser(
        self,
        html: str,
        plan: DiscoveryPlan,
    ) -> list[VehicleListing]:

        return self.search_parser_impl.parse(
            html,
            plan,
        )

    # ---------------------------------------------------------
    # Parser do detalhe
    # ---------------------------------------------------------

    def detail_parser(
        self,
        html: str,
        listing: VehicleListing,
    ) -> None:

        self.detail_parser_impl.parse(
            html,
            listing,
        )
    