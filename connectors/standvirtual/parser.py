from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from models.discovery_plan import DiscoveryPlan
from models.vehicle_listing import VehicleListing


class StandvirtualParser:
    """
    Parser responsável por extrair anúncios do Standvirtual.
    """

    BASE_URL = "https://www.standvirtual.com"

    def parse(
        self,
        html: str,
        plan: DiscoveryPlan,
    ) -> list[VehicleListing]:

        soup = BeautifulSoup(
            html,
            "lxml",
        )

        articles = soup.find_all("article")

        listings: list[VehicleListing] = []

        ignored = 0

        for article in articles:

            listing = self._parse_article(article)

            if listing is None:

                ignored += 1

                continue

            listings.append(listing)

        return listings

    def _parse_article(
        self,
        article: Tag,
    ) -> VehicleListing | None:

        link = self._link(article)

        if link is None:
            return None

        title = self._title(link)

        if not title:
            return None

        url = urljoin(
            self.BASE_URL,
            link["href"],
        )

        return VehicleListing(

            source="Standvirtual",

            external_id=self._extract_id(url),

            title=title,

            url=url,

            price=self._price(article),

            currency="EUR",

            location=self._location(article),

            description="",

            image_url=self._image(article),

            created_at=datetime.now(),

            year=self._year(article),

            mileage=self._mileage(article),

            fuel=self._fuel(article),

            gearbox=self._gearbox(article),

            power=self._power(article),

            engine=self._engine(article),

        )

    # ---------------------------------------------------------
    # Elementos principais
    # ---------------------------------------------------------

    def _link(
        self,
        article: Tag,
    ) -> Tag | None:

        heading = article.find("h2")

        if heading is None:
            return None

        return heading.find(
            "a",
            href=True,
        )

    def _title(
        self,
        link: Tag,
    ) -> str:

        return link.get_text(strip=True)

    def _price(
        self,
        article: Tag,
    ) -> float | None:

        h3 = article.find("h3")

        if h3 is None:
            return None

        text = h3.get_text(
            " ",
            strip=True,
        )

        digits = re.sub(
            r"\D",
            "",
            text,
        )

        if not digits:
            return None

        return float(digits)

    def _image(
        self,
        article: Tag,
    ) -> str | None:

        img = article.find("img")

        if img is None:
            return None

        return img.get("src")

    def _location(
        self,
        article: Tag,
    ) -> str:

        return ""

    # ---------------------------------------------------------
    # Características
    # ---------------------------------------------------------

    def _year(
        self,
        article: Tag,
    ) -> int | None:

        return None

    def _mileage(
        self,
        article: Tag,
    ) -> int | None:

        return None

    def _fuel(
        self,
        article: Tag,
    ) -> str | None:

        return None

    def _gearbox(
        self,
        article: Tag,
    ) -> str | None:

        return None

    def _power(
        self,
        article: Tag,
    ) -> int | None:

        return None

    def _engine(
        self,
        article: Tag,
    ) -> int | None:

        return None

    # ---------------------------------------------------------
    # Auxiliares
    # ---------------------------------------------------------

    def _extract_id(
        self,
        url: str,
    ) -> str:

        match = re.search(
            r"ID([A-Za-z0-9]+)",
            url,
        )

        if match:
            return match.group(1)

        return url.rstrip("/").split("/")[-1]
