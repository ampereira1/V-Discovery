from __future__ import annotations

from abc import ABC, abstractmethod

from connectors.base import BaseConnector

from models.connector_info import ConnectorInfo
from models.discovery_plan import DiscoveryPlan
from models.search_result import SearchResult
from models.vehicle_listing import VehicleListing

from network.downloader import Downloader


class MarketplaceConnector(BaseConnector, ABC):
    """
    Classe base para todos os marketplaces.

    Implementa todo o fluxo comum de pesquisa.

    Os conectores concretos apenas precisam de implementar:

        • build_url()

        • search_parser()

        • detail_parser()
    """

    def __init__(
        self,
    ) -> None:

        self.downloader = Downloader()

    # ---------------------------------------------------------
    # Informação do connector
    # ---------------------------------------------------------

    @property
    @abstractmethod
    def info(
        self,
    ) -> ConnectorInfo:
        """
        Informação do connector.
        """

        raise NotImplementedError

    # ---------------------------------------------------------
    # Métodos específicos do marketplace
    # ---------------------------------------------------------

    @abstractmethod
    def build_url(
        self,
        plan: DiscoveryPlan,
    ) -> str:
        """
        Constrói a URL de pesquisa.
        """

        raise NotImplementedError

    @abstractmethod
    def search_parser(
        self,
        html: str,
        plan: DiscoveryPlan,
    ) -> list[VehicleListing]:
        """
        Interpreta a página de pesquisa.
        """

        raise NotImplementedError

    @abstractmethod
    def detail_parser(
        self,
        html: str,
        listing: VehicleListing,
    ) -> None:
        """
        Enriquece um anúncio usando a página de detalhe.
        """

        raise NotImplementedError

    # ---------------------------------------------------------
    # API Pública
    # ---------------------------------------------------------

    def search(
        self,
        plan: DiscoveryPlan,
    ) -> SearchResult:
        """
        Executa uma pesquisa completa.
        """

        #
        # Construir URL
        #

        url = self.build_url(
            plan,
        )

        #
        # Download da pesquisa
        #

        search_html = self.downloader.get(
            url,
        )

        #
        # Parser da pesquisa
        #

        listings = self.search_parser(
            search_html,
            plan,
        )

        #
        # Enriquecer anúncios
        #

        for listing in listings:

            detail_html = self.downloader.get(
                str(listing.url),
            )

            self.detail_parser(
                detail_html,
                listing,
            )

        #
        # Construir resultado
        #

        return SearchResult(

            connector=self.info.name,

            listings=listings,

            total_found=len(
                listings,
            ),

            execution_time=0.0,

        )