from __future__ import annotations

from datetime import datetime, timedelta

from connectors.base import BaseConnector

from models.connector_info import ConnectorInfo
from models.connector_type import ConnectorType
from models.discovery_plan import DiscoveryPlan
from models.search_result import SearchResult
from models.vehicle_listing import VehicleListing


class DummyConnector(BaseConnector):
    """
    Connector de teste.

    Devolve anúncios fictícios para validar a arquitetura
    do V-Discovery sem recorrer a scraping.
    """

    @property
    def info(self) -> ConnectorInfo:

        return ConnectorInfo(

            name="Dummy",

            connector_type=ConnectorType.MARKETPLACE,

            enabled=True,

        )

    def execute(
        self,
        plan: DiscoveryPlan,
    ) -> SearchResult:

        now = datetime.now()

        listings = [

            VehicleListing(

                source=self.info.name,

                external_id="DUMMY001",

                title="Toyota RAV4 2.0 D-4D",

                url="https://dummy.local/listing/1",

                price=12900,

                currency="EUR",

                location="Braga",

                description="SUV em excelente estado.",

                image_url="https://dummy.local/images/1.jpg",

                created_at=now,

                brand="Toyota",

                model="RAV4",

                year=2017,

                mileage=182000,

                fuel="Diesel",

                gearbox="Manual",

                power=143,

                engine="2.0",

                doors=5,

                seats=5,

                colour="Cinzento",

                national=True,

            ),

            VehicleListing(

                source=self.info.name,

                external_id="DUMMY002",

                title="Nissan Qashqai 1.5 dCi",

                url="https://dummy.local/listing/2",

                price=13850,

                currency="EUR",

                location="Porto",

                description="Único proprietário.",

                image_url="https://dummy.local/images/2.jpg",

                created_at=now,

                brand="Nissan",

                model="Qashqai",

                year=2018,

                mileage=154000,

                fuel="Diesel",

                gearbox="Manual",

                power=110,

                engine="1.5",

                doors=5,

                seats=5,

                colour="Branco",

                national=True,

            ),

            VehicleListing(

                source=self.info.name,

                external_id="DUMMY003",

                title="Honda CR-V 2.2 i-DTEC",

                url="https://dummy.local/listing/3",

                price=11900,

                currency="EUR",

                location="Lisboa",

                description="Livro de revisões completo.",

                image_url="https://dummy.local/images/3.jpg",

                created_at=now,

                brand="Honda",

                model="CR-V",

                year=2015,

                mileage=210000,

                fuel="Diesel",

                gearbox="Manual",

                power=150,

                engine="2.2",

                doors=5,

                seats=5,

                colour="Preto",

                national=False,

            ),

        ]

        return SearchResult(

            connector_name=self.info.name,

            listings=listings,

            execution_time=timedelta(milliseconds=150),

            reported_total=len(listings),

        )

    def search(
        self,
        plan: DiscoveryPlan,
    ) -> SearchResult:
        """Compatibility wrapper so DummyConnector implements BaseConnector.search.

        Keeps the existing `execute` implementation intact and simply delegates
        to it.
        """
        return self.execute(plan)