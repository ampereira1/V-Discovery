from __future__ import annotations

import json
import re
from datetime import datetime
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, Tag

from models.discovery_plan import DiscoveryPlan
from models.vehicle_listing import VehicleListing


class OlxSearchParser:
    """Parser da página de resultados do OLX."""

    BASE_URL = "https://www.olx.pt"

    MODEL_ALIASES = {
        "ml": [
            "ml",
            "classm",
            "classem",
            "mclass",
            "m-class",
            "class-m",
        ],
        "classm": [
            "ml",
            "classm",
            "classem",
            "mclass",
            "m-class",
            "class-m",
        ],
        "classem": [
            "ml",
            "classm",
            "classem",
            "mclass",
            "m-class",
            "class-m",
        ],
    }

    def parse(
        self,
        html: str,
        plan: DiscoveryPlan,
    ) -> list[VehicleListing]:

        soup = BeautifulSoup(html, "lxml")

        listings: list[VehicleListing] = []
        seen_urls: set[str] = set()

        # Contadores de diagnóstico
        debug = {
            "ld_json_scripts": 0,
            "ld_json_objects": 0,
            "ld_json_listing_links": 0,
            "ld_json_no_title": 0,
            "ld_json_filter_rejected": 0,
            "ld_json_added": 0,
            "anchor_total": 0,
            "anchor_listing_links": 0,
            "anchor_no_title": 0,
            "anchor_filter_rejected": 0,
            "anchor_added": 0,
            "anchor_rejected_no_id": 0,
        }

        # ---------------------------------------------------------
        # 1. JSON-LD
        # ---------------------------------------------------------
        self._parse_ld_json(
            soup,
            plan,
            listings,
            seen_urls,
            debug,
        )

        # ---------------------------------------------------------
        # 2. Links <a>
        # ---------------------------------------------------------
        self._parse_anchor_listings(
            soup,
            plan,
            listings,
            seen_urls,
            debug,
        )

        return listings

    # =============================================================
    # JSON-LD
    # =============================================================

    def _parse_ld_json(
        self,
        soup: BeautifulSoup,
        plan: DiscoveryPlan,
        listings: list[VehicleListing],
        seen_urls: set[str],
        debug: dict,
    ) -> None:

        script_tags = soup.find_all(
            "script",
            type="application/ld+json",
        )

        debug["ld_json_scripts"] = len(script_tags)

        for script in script_tags:
            content = script.string

            if not content:
                continue

            try:
                data = json.loads(content)
            except json.JSONDecodeError:
                continue

            objects = self._iter_ld_json_objects(data)

            for item in objects:
                debug["ld_json_objects"] += 1

                url = self._extract_ld_url(item)

                if not url:
                    continue

                if not self._is_listing_link(url):
                    continue

                debug["ld_json_listing_links"] += 1

                url = (
                    urljoin(self.BASE_URL, url)
                    if url.startswith("/")
                    else url
                )
                url = self._canonicalize_url(url)

                if url in seen_urls:
                    continue

                title = self._extract_ld_title(item)

                if not title:
                    debug["ld_json_no_title"] += 1
                    continue

                if not self._matches_filters(title, plan):
                    debug["ld_json_filter_rejected"] += 1
                    continue

                brand, model = self._split_title(title)

                listings.append(
                    VehicleListing(
                        source="OLX",
                        external_id=self._extract_id(url),
                        title=title,
                        brand=brand,
                        model=model,
                        url=url,
                        price=self._extract_ld_price(item),
                        currency=self._extract_ld_currency(item) or "EUR",
                        location=self._extract_ld_location(item),
                        description="",
                        image_url=self._extract_ld_image(item),
                        created_at=datetime.now(),
                        year=None,
                        mileage=None,
                        fuel=None,
                        gearbox=None,
                        power=None,
                        engine=None,
                    )
                )

                seen_urls.add(url)
                debug["ld_json_added"] += 1

    def _iter_ld_json_objects(
        self,
        data: object,
    ) -> list[dict]:

        objects: list[dict] = []

        if isinstance(data, list):
            for item in data:
                objects.extend(
                    self._iter_ld_json_objects(item)
                )

            return objects

        if isinstance(data, dict):

            if "itemListElement" in data:

                for item in data["itemListElement"]:

                    if (
                        isinstance(item, dict)
                        and "item" in item
                    ):
                        objects.extend(
                            self._iter_ld_json_objects(
                                item["item"]
                            )
                        )
                    else:
                        objects.extend(
                            self._iter_ld_json_objects(item)
                        )

                return objects

            if (
                "item" in data
                and isinstance(
                    data["item"],
                    (dict, list),
                )
            ):
                objects.extend(
                    self._iter_ld_json_objects(
                        data["item"]
                    )
                )

                return objects

            objects.append(data)

        return objects

    def _extract_ld_url(
        self,
        item: dict,
    ) -> str | None:

        url = item.get("url")

        if url:
            return url

        main_entity = item.get("mainEntityOfPage")

        if isinstance(main_entity, str):
            return main_entity

        return None

    def _extract_ld_title(
        self,
        item: dict,
    ) -> str | None:

        title = (
            item.get("name")
            or item.get("headline")
            or item.get("description")
        )

        if isinstance(title, str) and title.strip():
            return title.strip()

        return None

    def _extract_ld_price(
        self,
        item: dict,
    ) -> float | None:

        price = item.get("price")

        if price is None:

            offers = item.get("offers")

            if isinstance(offers, dict):
                price = offers.get("price")

            elif isinstance(offers, list):

                for offer in offers:

                    if (
                        isinstance(offer, dict)
                        and "price" in offer
                    ):
                        price = offer["price"]
                        break

        if price is None:
            return None

        if isinstance(price, (int, float)):
            return float(price)

        if isinstance(price, str):

            normalized = price.strip()

            normalized = (
                normalized
                .replace("\xa0", "")
                .replace("€", "")
            )

            normalized = re.sub(
                r"[^\d,\.]",
                "",
                normalized,
            )

            if "," in normalized and "." not in normalized:
                normalized = normalized.replace(",", ".")

            elif (
                normalized.count(",") > 0
                and normalized.count(".") > 0
            ):
                normalized = (
                    normalized
                    .replace(".", "")
                    .replace(",", ".")
                )

            try:
                return float(normalized)

            except ValueError:
                return None

        return None

    def _extract_ld_currency(
        self,
        item: dict,
    ) -> str | None:

        currency = item.get("priceCurrency")

        if isinstance(currency, str):
            return currency.strip().upper()

        offers = item.get("offers")

        if isinstance(offers, dict):

            currency = offers.get("priceCurrency")

            if isinstance(currency, str):
                return currency.strip().upper()

        return None

    def _extract_ld_location(
        self,
        item: dict,
    ) -> str | None:

        area_served = item.get("areaServed")

        if isinstance(area_served, dict):

            location = area_served.get("name")

            if isinstance(location, str):
                return location.strip()

        return None

    def _extract_ld_image(
        self,
        item: dict,
    ) -> str | None:

        image = item.get("image")

        if isinstance(image, str):
            return image

        if isinstance(image, list) and image:

            first = image[0]

            if isinstance(first, str):
                return first

        return None

    # =============================================================
    # ANCHOR PARSER
    # =============================================================

    def _parse_anchor_listings(
        self,
        soup: BeautifulSoup,
        plan: DiscoveryPlan,
        listings: list[VehicleListing],
        seen_urls: set[str],
        debug: dict,
    ) -> None:

        anchors = soup.find_all(
            "a",
            href=True,
        )

        debug["anchor_total"] = len(anchors)

        for anchor in anchors:

            href = anchor["href"]

            # -----------------------------------------------------
            # Diagnóstico específico da regra "ID"
            # -----------------------------------------------------
            if (
                ("/d/" in href or "/anuncio/" in href)
                and "ID" not in href
            ):
                debug["anchor_rejected_no_id"] += 1

            # -----------------------------------------------------
            # Verificação normal
            # -----------------------------------------------------
            if not self._is_listing_link(href):
                continue

            # Incrementar APENAS uma vez
            debug["anchor_listing_links"] += 1

            url = urljoin(
                self.BASE_URL,
                href,
            )
            url = self._canonicalize_url(url)

            if url in seen_urls:
                continue

            # -----------------------------------------------------
            # Título
            #
            # No HTML atual do OLX o título aparece frequentemente
            # no atributo alt da imagem:
            #
            # <img alt="Mercedes ML320 CDI" ...>
            #
            # Por isso _title() tenta várias estratégias.
            # -----------------------------------------------------
            title = self._title(anchor)

            if not title:
                debug["anchor_no_title"] += 1
                continue

            # -----------------------------------------------------
            # Filtro básico pelo modelo
            #
            # IMPORTANTE:
            # Neste momento ainda não tentamos validar:
            #   - preço
            #   - quilometragem
            #   - nacional
            #
            # Esses dados não estão disponíveis de forma fiável
            # neste <a>. Serão tratados posteriormente na página
            # individual do anúncio.
            # -----------------------------------------------------
            if not self._matches_filters(title, plan):
                debug["anchor_filter_rejected"] += 1
                continue

            brand, model = self._split_title(title)

            listings.append(
                VehicleListing(
                    source="OLX",
                    external_id=self._extract_id(url),
                    title=title,
                    brand=brand,
                    model=model,
                    url=url,
                    price=self._price(anchor),
                    currency="EUR",
                    location=None,
                    description="",
                    image_url=self._image(anchor),
                    created_at=datetime.now(),
                    year=None,
                    mileage=None,
                    fuel=None,
                    gearbox=None,
                    power=None,
                    engine=None,
                )
            )

            seen_urls.add(url)

            debug["anchor_added"] += 1

    # =============================================================
    # CANONICAL URL
    # =============================================================

    def _canonicalize_url(
        self,
        url: str,
    ) -> str:
        """Remove parâmetros de pesquisa que não identificam o anúncio."""
        return url.split("?", 1)[0]

    # =============================================================
    # LISTING LINK
    # =============================================================

    def _is_listing_link(
        self,
        href: str,
    ) -> bool:

        if not href:
            return False

        if (
            href.startswith("javascript:")
            or href.startswith("#")
        ):
            return False

        if "/d/" not in href and "/anuncio/" not in href:
            return False

        # Mantemos a regra atual do parser:
        # o URL do anúncio tem de conter "ID".
        if "ID" not in href:
            return False

        if (
            href.startswith("http://")
            or href.startswith("https://")
        ):

            parsed = urlparse(href)

            if not parsed.netloc.endswith("olx.pt"):
                return False

        return True

    # =============================================================
    # TITLE
    # =============================================================

    def _title(
        self,
        anchor: Tag,
    ) -> str | None:

        # ---------------------------------------------------------
        # 1. <h2>
        # ---------------------------------------------------------
        heading = anchor.find("h2")

        if heading:

            title = heading.get_text(
                " ",
                strip=True,
            )

            if title:
                return title

        # ---------------------------------------------------------
        # 2. <img alt="...">
        #
        # No HTML atual do OLX este é o caso mais importante.
        # Exemplo:
        #
        # <img alt="Mercedes ML320 CDI" ...>
        # ---------------------------------------------------------
        image = anchor.find("img")

        if image:

            alt = image.get("alt")

            if isinstance(alt, str):

                alt = alt.strip()

                if alt:
                    return alt

        # ---------------------------------------------------------
        # 3. Texto visível
        # ---------------------------------------------------------
        text = anchor.get_text(
            " ",
            strip=True,
        )

        if text:
            return text

        return None

    # =============================================================
    # FILTERS
    # =============================================================

    def _matches_filters(
        self,
        title: str,
        plan: DiscoveryPlan,
    ) -> bool:

        filters = plan.filters

        if not filters.model:
            return True

        wanted = (
            filters.model
            .lower()
            .replace(" ", "")
            .replace("-", "")
        )

        title_text = (
            title
            .lower()
            .replace(" ", "")
            .replace("-", "")
        )

        aliases = self.MODEL_ALIASES.get(
            wanted,
            [wanted],
        )

        return any(
            alias in title_text
            for alias in aliases
        )

    # =============================================================
    # PRICE
    # =============================================================

    def _price(
        self,
        anchor: Tag,
    ) -> float | None:

        # ---------------------------------------------------------
        # IMPORTANTE:
        #
        # A página de resultados do OLX que estamos a analisar
        # não coloca de forma fiável o preço dentro do <a>.
        #
        # Não devemos pegar em todos os números do texto porque
        # isso mistura:
        #
        #   ML320
        #   2009
        #   180.000 km
        #   preço
        #
        # Exemplo do problema anterior:
        #
        #   "ML350 Gasolina 144.000kms"
        #
        # acabava por gerar:
        #
        #   350144000
        #
        # Por isso, por enquanto, devolvemos None quando não
        # encontramos explicitamente um elemento de preço.
        # ---------------------------------------------------------

        price_tag = anchor.find(
            class_=re.compile(
                r"price|pre[oç]o|valor",
                re.I,
            )
        )

        if not price_tag:
            return None

        text = price_tag.get_text(
            " ",
            strip=True,
        )

        if not text:
            return None

        # Aceitar formatos como:
        #
        # 7 900 €
        # 7900 €
        # 7.900 €
        #
        # mas apenas dentro do elemento que aparenta ser
        # especificamente o preço.

        match = re.search(
            r"(\d[\d\s\.,]*)\s*€?",
            text,
        )

        if not match:
            return None

        normalized = (
            match.group(1)
            .replace("\xa0", "")
            .replace(" ", "")
        )

        # Formato português:
        # 7.900 -> 7900
        # 7.900,50 -> 7900.50
        if "," in normalized:

            normalized = (
                normalized
                .replace(".", "")
                .replace(",", ".")
            )

        else:
            # Sem vírgula, um ponto entre grupos de 3
            # representa normalmente separador de milhares.
            if re.fullmatch(
                r"\d{1,3}(?:\.\d{3})+",
                normalized,
            ):
                normalized = normalized.replace(".", "")

        try:
            return float(normalized)

        except ValueError:
            return None

    # =============================================================
    # IMAGE
    # =============================================================

    def _image(
        self,
        anchor: Tag,
    ) -> str | None:

        img = anchor.find("img")

        if img is None:
            return None

        source = (
            img.get("src")
            or img.get("data-src")
        )

        if not isinstance(source, str) or not source.strip():
            return None

        source = source.strip()

        # O OLX por vezes usa um SVG local quando um anúncio não tem
        # fotografia. Não é uma fotografia do veículo e, além disso, o
        # VehicleListing exige uma URL absoluta.
        if "no_thumbnail" in source:
            return None

        return urljoin(
            self.BASE_URL,
            source,
        )

    # =============================================================
    # TITLE → BRAND / MODEL
    # =============================================================

    def _split_title(
        self,
        title: str,
    ) -> tuple[str | None, str | None]:

        parts = title.split()

        if not parts:
            return None, None

        return (
            parts[0],
            " ".join(parts[1:])
            if len(parts) > 1
            else None,
        )

    # =============================================================
    # EXTERNAL ID
    # =============================================================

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

        return (
            url.rstrip("/")
            .split("/")[-1]
        )
