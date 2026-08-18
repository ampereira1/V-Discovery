from __future__ import annotations

import re

from bs4 import BeautifulSoup, Tag

from models.vehicle_listing import VehicleListing


class StandvirtualDetailParser:
    """
    Parser responsável por extrair informação
    da página de detalhe do Standvirtual.
    """

    VALID_FIELDS = {

        "Marca",
        "Modelo",
        "Versão",

        "Cor",

        "Nº de portas",
        "Lotação",

        "Combustível",
        "Tipo de Caixa",
        "Cilindrada",
        "Potência",

        "Ano",
        "Quilómetros",

        "Origem",

    }

    IGNORED_VALUES = {

        "Informações básicas",
        "Especificações técnicas",
        "Estado e histórico",
        "Financiamento e custos",

    }

    # ---------------------------------------------------------
    # API Pública
    # ---------------------------------------------------------

    def parse(
        self,
        html: str,
        listing: VehicleListing,
    ) -> None:

        soup = BeautifulSoup(
            html,
            "lxml",
        )

        section = self._find_details_section(
            soup,
        )

        if section is None:
            return

        fields = self._extract_fields(
            section,
        )

        self._fill_listing(
            listing,
            fields,
        )
    # ---------------------------------------------------------
    # Auxiliares
    # ---------------------------------------------------------

    def _value(
        self,
        fields: dict[str, str],
        key: str,
    ) -> str | None:
        """
        Obtém um valor do dicionário.
        """

        value = fields.get(key)

        if value is None:
            return None

        value = value.strip()

        return value or None

    def _clean_number(
        self,
        value: str | None,
    ) -> str | None:
        """
        Extrai apenas a parte numérica.

        Exemplos:

            "167 734 km" -> "167734"
            "956 cm3"    -> "956"
            "34 cv"      -> "34"
        """

        if value is None:
            return None

        match = re.search(
            r"\d+(?:\s\d+)*",
            value,
        )

        if match is None:
            return None

        return match.group().replace(
            " ",
            "",
        )

    def _to_int(
        self,
        value: str | None,
    ) -> int | None:

        if value is None:
            return None

        try:

            return int(value)

        except (TypeError, ValueError):

            return None

    def _to_bool(
        self,
        value: str | None,
    ) -> bool | None:

        if value is None:
            return None

        value = value.strip().lower()

        if value == "nacional":

            return True

        if value in {

            "importado",
            "importação",

        }:

            return False

        return None
    # ---------------------------------------------------------
    # Localização da secção "Detalhes"
    # ---------------------------------------------------------

    def _find_details_section(
        self,
        soup: BeautifulSoup,
    ) -> Tag | None:

        for section in soup.find_all("section"):

            text = section.get_text(
                "\n",
                strip=True,
            )

            if (

                "Detalhes" in text
                and "Marca" in text
                and "Modelo" in text

            ):

                return section

        return None

    # ---------------------------------------------------------
    # Extrai Campo -> Valor
    # ---------------------------------------------------------

    def _extract_fields(
        self,
        section: Tag,
    ) -> dict[str, str]:

        lines = [

            line.strip()

            for line in section.get_text(
                "\n",
                strip=True,
            ).splitlines()

            if line.strip()

        ]

        fields: dict[str, str] = {}

        i = 0

        while i < len(lines):

            line = lines[i]

            if line not in self.VALID_FIELDS:

                i += 1
                continue

            j = i + 1

            while j < len(lines):

                value = lines[j]

                #
                # Encontrou outro campo.
                #

                if value in self.VALID_FIELDS:

                    break

                #
                # Ignorar títulos.
                #

                if value in self.IGNORED_VALUES:

                    j += 1
                    continue

                fields[line] = value

                break

            i += 1

        return fields

    # ---------------------------------------------------------
    # Preenche o VehicleListing
    # ---------------------------------------------------------

    def _fill_listing(
        self,
        listing: VehicleListing,
        fields: dict[str, str],
    ) -> None:

        listing.brand = self._value(
            fields,
            "Marca",
        )

        listing.model = self._value(
            fields,
            "Modelo",
        )

        listing.colour = self._value(
            fields,
            "Cor",
        )

        listing.fuel = self._value(
            fields,
            "Combustível",
        )

        listing.gearbox = self._value(
            fields,
            "Tipo de Caixa",
        )

        listing.engine = self._clean_number(

            self._value(
                fields,
                "Cilindrada",
            )

        )

        listing.power = self._to_int(

            self._clean_number(

                self._value(
                    fields,
                    "Potência",
                )

            )

        )

        listing.year = self._to_int(

            self._value(
                fields,
                "Ano",
            )

        )

        listing.mileage = self._to_int(

            self._clean_number(

                self._value(
                    fields,
                    "Quilómetros",
                )

            )

        )

        listing.doors = self._to_int(

            self._value(
                fields,
                "Nº de portas",
            )

        )

        listing.seats = self._to_int(

            self._value(
                fields,
                "Lotação",
            )

        )

        listing.national = self._to_bool(

            self._value(
                fields,
                "Origem",
            )

        )