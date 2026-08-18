from __future__ import annotations

import re
from datetime import datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from models.discovery_plan import DiscoveryPlan
from models.vehicle_listing import VehicleListing


class StandvirtualSearchParser:
    """
    Parser da página de resultados do Standvirtual.

    Extrai apenas a informação disponível na listagem
    e aplica filtros locais.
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

            #
            # Aplicar filtros locais
            #

            if not self._matches_filters(
                listing,
                plan,
            ):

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

        url = urljoin(
            self.BASE_URL,
            link["href"],
        )

        title = self._title(link)

        if not title:
            return None

        brand, model = self._split_title(title)

        engine, power = self._specs(article)

        return VehicleListing(

            source="Standvirtual",

            external_id=self._extract_id(url),

            title=title,

            brand=brand,

            model=model,

            url=url,

            price=self._price(article),

            currency="EUR",

            location=None,

            description="",

            image_url=self._image(article),

            created_at=datetime.now(),

            year=None,

            mileage=None,

            fuel=None,

            gearbox=None,

            power=power,

            engine=engine,

        )

    # ---------------------------------------------------------
    # Filtros locais
    # ---------------------------------------------------------

    def _matches_filters(
        self,
        listing: VehicleListing,
        plan: DiscoveryPlan,
    ) -> bool:
        """
        Aplica filtros locais aos anúncios.

        Nesta primeira versão apenas filtramos
        pelo modelo.
        """

        filters = plan.filters

        #
        # Modelo
        #

        if filters.model:

            def _norm(s: str) -> str:
                return (
                    (s or "")
                    .lower()
                    .replace(" ", "")
                    .replace("-", "")
                )

            wanted = _norm(filters.model)

            title = _norm(listing.title)

            model = _norm(listing.model or "")

            # Match against title or the parsed model field
            if wanted not in title and wanted not in model:

                # Try simple language variants (class <-> classe)
                alt = wanted.replace("class", "classe")
                alt = alt.replace("classeclasse", "classe")

                alt2 = wanted.replace("classe", "class")

                if alt not in title and alt not in model and alt2 not in title and alt2 not in model:
                        # Try known model aliases from the URL builder (e.g. ML <-> Class M)
                        try:
                            from connectors.standvirtual.urls import StandvirtualUrlBuilder

                            builder = StandvirtualUrlBuilder()

                            desired_slug = builder._model_slug(
                                filters.brand, filters.model
                            )

                            aliases = [
                                k[1]
                                for k, v in StandvirtualUrlBuilder.MODEL_SLUGS.items()
                                if v == desired_slug
                            ]

                            matched = False

                            for a in aliases:
                                a_norm = _norm(a)
                                if a_norm in title or a_norm in model:
                                    matched = True
                                    break

                            if not matched:
                                return False

                        except Exception:
                            return False

        return True

    # ---------------------------------------------------------
    # Campos principais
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

        digits = re.sub(
            r"\D",
            "",
            h3.get_text(" ", strip=True),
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

    # ---------------------------------------------------------
    # Especificações
    # ---------------------------------------------------------

    def _specs(
        self,
        article: Tag,
    ) -> tuple[int | None, int | None]:

        """
        Extrai cilindrada e potência.

        Exemplo:

            1998 cm3 • 163 cv
        """

        for p in article.find_all("p"):

            text = p.get_text(
                " ",
                strip=True,
            )

            if "cm3" not in text:
                continue

            engine = None
            power = None

            engine_match = re.search(
                r"(\d+)\s*cm3",
                text,
            )

            if engine_match:

                engine = int(
                    engine_match.group(1)
                )

            power_match = re.search(
                r"(\d+)\s*cv",
                text,
                re.IGNORECASE,
            )

            if power_match:

                power = int(
                    power_match.group(1)
                )

            return engine, power

        return None, None

    # ---------------------------------------------------------
    # Auxiliares
    # ---------------------------------------------------------

    def _split_title(
        self,
        title: str,
    ) -> tuple[str | None, str | None]:

        """
        Separa marca e modelo.

        Toyota RAV4 2.2 D-4D

        →

        Toyota
        RAV4 2.2 D-4D
        """

        parts = title.split()

        if not parts:
            return None, None

        brand = parts[0]

        model = " ".join(parts[1:])

        return brand, model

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
