from __future__ import annotations

import unicodedata

from connectors.marketplace.marketplace_connector import MarketplaceConnector

from .urls import OlxUrlBuilder
from .parsers.search_parser import OlxSearchParser
from .parsers.detail_parser import OlxDetailParser

from models.connector_info import ConnectorInfo
from models.connector_type import ConnectorType
from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters
from models.search_result import SearchResult
from models.vehicle_listing import VehicleListing


class OlxConnector(MarketplaceConnector):
    """Connector OLX Portugal."""

    def __init__(
        self,
    ) -> None:

        super().__init__()

        self.url_builder = OlxUrlBuilder()
        self.search_parser_impl = OlxSearchParser()
        self.detail_parser_impl = OlxDetailParser()

    @property
    def info(
        self,
    ) -> ConnectorInfo:

        return ConnectorInfo(
            name="OLX",
            connector_type=ConnectorType.MARKETPLACE,
            enabled=True,
        )

    def build_url(
        self,
        plan: DiscoveryPlan,
    ) -> str:

        return self.url_builder.build(
            plan,
        )

    def search_parser(
        self,
        html: str,
        plan: DiscoveryPlan,
    ) -> list[VehicleListing]:
        return self.search_parser_impl.parse(
            html,
            plan,
        )

    def detail_parser(
        self,
        html: str,
        listing: VehicleListing,
    ) -> None:

        self.detail_parser_impl.parse(
            html,
            listing,
        )

    def search(
        self,
        plan: DiscoveryPlan,
    ) -> SearchResult:
        """Pesquisa anúncios e enriquece cada URL no respetivo detalhe.

        A página individual do OLX bloqueia frequentemente o downloader HTTP.
        Por isso, ao contrário do fluxo genérico dos marketplaces, o HTML de
        detalhe não é pedido duas vezes: o ``OlxDetailParser`` recebe uma string
        vazia e faz a recolha através do Playwright.
        """
        search_html = self.downloader.get(self.build_url(plan))
        listings = self.search_parser(search_html, plan)

        filtered_listings: list[VehicleListing] = []

        for listing in listings:
            self.detail_parser("", listing)

            if self._matches_detail_filters(listing, plan.filters):
                filtered_listings.append(listing)

        return SearchResult(
            connector=self.info.name,
            listings=filtered_listings,
            total_found=len(filtered_listings),
            execution_time=0.0,
        )

    def _matches_detail_filters(
        self,
        listing: VehicleListing,
        filters: VehicleFilters,
    ) -> bool:
        """Valida filtros que só são fiáveis na página individual OLX."""
        numeric_filters = (
            (listing.price, filters.min_price, filters.max_price),
            (listing.year, filters.min_year, filters.max_year),
            (listing.mileage, filters.min_mileage, filters.max_mileage),
        )

        for value, minimum, maximum in numeric_filters:
            if minimum is not None and (value is None or value < minimum):
                return False
            if maximum is not None and (value is None or value > maximum):
                return False

        text_filters = (
            (listing.fuel, filters.fuel),
            (listing.gearbox, filters.gearbox),
            (listing.colour, filters.colour),
        )

        for value, wanted in text_filters:
            if wanted and (not value or self._normalise(value) != self._normalise(wanted)):
                return False

        if (
            filters.national is not None
            and listing.national is not filters.national
        ):
            return False

        if filters.location:
            if not listing.location:
                return False
            if self._normalise(filters.location) not in self._normalise(listing.location):
                return False

        return True

    def _normalise(
        self,
        value: str,
    ) -> str:
        """Normaliza texto português para comparação de filtros."""
        return "".join(
            character
            for character in unicodedata.normalize("NFD", value.casefold())
            if unicodedata.category(character) != "Mn"
        ).strip()
