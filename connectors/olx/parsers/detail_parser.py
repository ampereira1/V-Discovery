from __future__ import annotations

import json
import re
import unicodedata

from bs4 import BeautifulSoup

from models.vehicle_listing import VehicleListing


class OlxDetailParser:
    """Enriquece um anúncio OLX com os dados da respetiva página de detalhe."""

    def parse(
        self,
        html: str,
        listing: VehicleListing,
    ) -> None:
        """Atualiza ``listing`` sem substituir dados válidos por valores vazios.

        O downloader normal pode receber uma página de bloqueio do OLX. Quando o
        HTML recebido não contém o anúncio, recorre ao Playwright como fallback.
        Isto permite usar HTML já obtido (incluindo nos testes) e evita um pedido
        ao browser quando esse HTML é válido.
        """
        detail_html = html if self._is_detail_html(html) else None

        if not detail_html:
            detail_html = self._fetch_with_playwright(str(listing.url))

        if not detail_html:
            return

        soup = BeautifulSoup(detail_html, "lxml")
        jsonld = self._extract_jsonld(soup)
        vehicle = self._find_vehicle_jsonld(jsonld)

        if vehicle:
            self._apply_jsonld(listing, vehicle)

        fields = self._extract_visible_fields(soup)
        self._apply_visible_fields(listing, fields)

        self._apply_fallbacks(listing, soup, jsonld)

    def _is_detail_html(self, html: str) -> bool:
        if not html or len(html) < 500:
            return False

        lowered = html.lower()
        return (
            "application/ld+json" in lowered
            or "quilómetros:" in lowered
            or "quilometros:" in lowered
        )

    def _fetch_with_playwright(self, url: str) -> str | None:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return None

        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True)
                context = browser.new_context(
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/151.0.0.0 Safari/537.36"
                    ),
                    locale="pt-PT",
                    viewport={"width": 1366, "height": 900},
                )
                page = context.new_page()
                response = page.goto(
                    url,
                    wait_until="domcontentloaded",
                    timeout=30000,
                )

                page.wait_for_timeout(2000)
                html = page.content()
                context.close()
                browser.close()
                return html
        except Exception:
            return None

    def _extract_jsonld(self, soup: BeautifulSoup) -> list[dict]:
        objects: list[dict] = []

        for script in soup.find_all("script", type="application/ld+json"):
            text = script.get_text(strip=True)
            if not text:
                continue

            try:
                data = json.loads(text)
            except json.JSONDecodeError:
                continue

            objects.extend(self._iter_json_objects(data))

        return objects

    def _iter_json_objects(self, data: object) -> list[dict]:
        if isinstance(data, dict):
            result = [data]
            for value in data.values():
                if isinstance(value, (dict, list)):
                    result.extend(self._iter_json_objects(value))
            return result

        if isinstance(data, list):
            result: list[dict] = []
            for item in data:
                if isinstance(item, (dict, list)):
                    result.extend(self._iter_json_objects(item))
            return result

        return []

    def _find_vehicle_jsonld(self, objects: list[dict]) -> dict | None:
        for item in objects:
            item_type = item.get("@type")
            if item_type == "Vehicle":
                return item
            if isinstance(item_type, list) and "Vehicle" in item_type:
                return item
        return None

    def _apply_jsonld(self, listing: VehicleListing, data: dict) -> None:
        self._set(listing, "title", self._clean_text(data.get("name")))
        self._set(
            listing,
            "description",
            self._clean_text(data.get("description")),
        )
        self._set(listing, "brand", self._brand_name(data.get("brand")))
        self._set(listing, "model", self._clean_text(data.get("model")))
        self._set(listing, "year", self._to_int(data.get("productionDate")))
        # O URL contém o ID público OLX (por exemplo, ``JwakM``). O campo
        # JSON-LD ``sku`` é um identificador interno numérico e não deve
        # substituir o ID que o conector usa para desduplicação.
        self._set_if_missing(
            listing,
            "external_id",
            self._clean_text(data.get("sku")),
        )
        self._set(listing, "image_url", self._image_url(data.get("image")))
        self._set(listing, "location", self._area_name(data.get("areaServed")))

        offers = data.get("offers")
        if not isinstance(offers, dict):
            return

        self._set(listing, "price", self._to_float(offers.get("price")))
        self._set(
            listing,
            "location",
            self._area_name(offers.get("areaServed")),
        )
        currency = self._clean_text(offers.get("priceCurrency"))
        if currency:
            self._set(listing, "currency", currency.upper())

    def _extract_visible_fields(self, soup: BeautifulSoup) -> dict[str, str]:
        fields: dict[str, str] = {}

        # Os dados técnicos do OLX estão em parágrafos do tipo "Campo: valor".
        # Limitar a procura a <p> e <li> evita apanhar texto agregado de contentores.
        for element in soup.find_all(["p", "li"]):
            text = element.get_text(" ", strip=True)
            match = re.fullmatch(r"\s*([^:]{1,80}):\s*(.+?)\s*", text)
            if not match:
                continue

            field = self._normalize_label(match.group(1))
            value = match.group(2).strip()
            if field and value:
                fields[field] = value

        return fields

    def _normalize_label(self, label: str) -> str | None:
        normalized = self._fold(label)
        aliases = {
            "ano": "year",
            "modelo": "model",
            "cilindrada": "engine",
            "combustivel": "fuel",
            "potencia": "power",
            "quilometros": "mileage",
            "tipo de caixa": "gearbox",
            "caixa": "gearbox",
            "portas": "doors",
            "lugares": "seats",
            "cor": "colour",
            "origem": "origin",
        }
        return aliases.get(normalized)

    def _apply_visible_fields(self, listing: VehicleListing, fields: dict[str, str]) -> None:
        values: dict[str, object] = {
            "model": fields.get("model"),
            "year": self._to_int(fields.get("year")),
            "engine": self._parse_engine(fields.get("engine")),
            "fuel": fields.get("fuel"),
            "power": self._to_int(fields.get("power")),
            "mileage": self._parse_mileage(fields.get("mileage")),
            "gearbox": fields.get("gearbox"),
            "doors": self._parse_range_max(fields.get("doors")),
            "seats": self._to_int(fields.get("seats")),
            "colour": fields.get("colour"),
        }

        for attribute, value in values.items():
            self._set(listing, attribute, value)

        origin = fields.get("origin")
        if origin and listing.national is None:
            normalized = self._fold(origin)
            if normalized.startswith("nacional"):
                listing.national = True
            elif normalized.startswith("importado"):
                listing.national = False

    def _apply_fallbacks(
        self,
        listing: VehicleListing,
        soup: BeautifulSoup,
        jsonld: list[dict],
    ) -> None:
        if not listing.title:
            heading = soup.find("h1")
            if heading:
                self._set_if_missing(
                    listing,
                    "title",
                    heading.get_text(" ", strip=True),
                )

        if listing.price is None:
            self._set_if_missing(listing, "price", self._extract_price(soup))

        if not listing.description:
            for item in jsonld:
                description = self._clean_text(item.get("description"))
                if description:
                    listing.description = description
                    break

        if not listing.location:
            self._set_if_missing(listing, "location", self._extract_location(soup))

    def _extract_price(self, soup: BeautifulSoup) -> float | None:
        for text in soup.stripped_strings:
            match = re.fullmatch(r"\s*(\d[\d .\u00a0,]*)\s*€\s*", text)
            if match:
                price = self._parse_price(match.group(1))
                if price is not None and price > 0:
                    return price
        return None

    def _extract_location(self, soup: BeautifulSoup) -> str | None:
        heading = soup.find(string=re.compile(r"^\s*Localiza[cç][aã]o\s*$", re.I))
        if not heading:
            return None

        container = heading.parent
        if not container:
            return None

        for candidate in container.find_all_next("p", limit=5):
            value = candidate.get_text(" ", strip=True)
            if value and self._fold(value) != "localizacao":
                return value
        return None

    def _parse_mileage(self, value: str | None) -> int | None:
        if not value:
            return None
        match = re.search(r"\d[\d.\s\u00a0]*", value)
        if not match:
            return None
        digits = re.sub(r"\D", "", match.group(0))
        return int(digits) if digits else None

    def _parse_engine(self, value: str | None) -> int | None:
        if not value:
            return None
        match = re.search(r"\d+(?:[.,]\d+)?", value)
        if not match:
            return None
        raw = match.group(0).replace(",", ".")
        try:
            number = float(raw)
        except ValueError:
            return None
        return int(round(number * 1000)) if number < 10 else int(round(number))

    def _parse_range_max(self, value: str | None) -> int | None:
        if not value:
            return None
        numbers = [int(number) for number in re.findall(r"\d+", value)]
        return max(numbers) if numbers else None

    def _parse_price(self, value: str) -> float | None:
        normalized = re.sub(r"[^\d,.]", "", value)
        if not normalized:
            return None
        if "," in normalized:
            normalized = normalized.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"\d{1,3}(?:\.\d{3})+", normalized):
            normalized = normalized.replace(".", "")
        try:
            return float(normalized)
        except ValueError:
            return None

    def _to_int(self, value: object) -> int | None:
        if isinstance(value, bool) or value is None:
            return None
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        if isinstance(value, str):
            match = re.search(r"\d+", value)
            return int(match.group(0)) if match else None
        return None

    def _to_float(self, value: object) -> float | None:
        if isinstance(value, bool) or value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            return self._parse_price(value)
        return None

    def _brand_name(self, value: object) -> str | None:
        if isinstance(value, dict):
            return self._clean_text(value.get("name"))
        return self._clean_text(value)

    def _area_name(self, value: object) -> str | None:
        if isinstance(value, dict):
            return self._clean_text(value.get("name"))
        if isinstance(value, str):
            return value.strip()
        return None

    def _image_url(self, value: object) -> str | None:
        if isinstance(value, str):
            return value.strip()
        if isinstance(value, list):
            for item in value:
                if isinstance(item, str) and item.strip():
                    return item.strip()
        return None

    def _clean_text(self, value: object) -> str | None:
        return value.strip() if isinstance(value, str) and value.strip() else None

    def _set_if_missing(self, listing: VehicleListing, attribute: str, value: object) -> None:
        if value is None or value == "":
            return
        if getattr(listing, attribute) in (None, ""):
            setattr(listing, attribute, value)

    def _set(self, listing: VehicleListing, attribute: str, value: object) -> None:
        if value is not None and value != "":
            setattr(listing, attribute, value)

    def _fold(self, value: str) -> str:
        return "".join(
            character
            for character in unicodedata.normalize("NFD", value.strip().lower())
            if unicodedata.category(character) != "Mn"
        )
