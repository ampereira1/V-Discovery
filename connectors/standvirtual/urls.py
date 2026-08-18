from __future__ import annotations

from urllib.parse import urlencode

from models.discovery_plan import DiscoveryPlan
from models.filters.vehicle_filter import VehicleFilters

from .filter_mapper import StandvirtualFilterMapper


class StandvirtualUrlBuilder:
    """
    Constrói URLs de pesquisa para o Standvirtual.
    """

    BASE_URL = "https://www.standvirtual.com/carros"

    #
    # Mapeamento entre o nome normalizado da marca e
    # o slug utilizado pelo Standvirtual.
    #

    BRAND_SLUGS = {

        "mercedes": "mercedes-benz",

    }

    # Alguns modelos exigem mapeamento para o slug usado no site
    MODEL_SLUGS = {
        # Normalize keys: (brand, model) -> site slug
        ("mercedes", "classm"): "classe-m",
        ("mercedes", "mclass"): "classe-m",
        ("mercedes", "ml"): "classe-m",
        ("mercedes", "ml270"): "classe-m",
        ("mercedes", "classem"): "classe-m",
    }

    def __init__(self) -> None:

        self.mapper = StandvirtualFilterMapper()

    def build(
        self,
        plan: DiscoveryPlan,
    ) -> str:
        """
        Constrói a URL de pesquisa a partir do DiscoveryPlan.
        """

        filters = plan.filters

        if not isinstance(filters, VehicleFilters):
            raise TypeError(
                "StandvirtualConnector apenas suporta VehicleFilters."
            )

        path = self.BASE_URL

        #
        # Marca
        #

        if filters.brand:
            path += f"/{self._slug(filters.brand)}"

        #
        # Modelo
        #

        if filters.model:
            path += f"/{self._model_slug(filters.brand, filters.model)}"

        #
        # Restantes filtros
        #

        params = self.mapper.to_query(filters)

        #
        # Marca e modelo já fazem parte do caminho.
        #

        params.pop("search[filter_enum_make]", None)
        params.pop("search[filter_enum_model]", None)

        # If we can resolve a specific model slug for the site, include it
        # as an explicit query parameter as some site endpoints rely on it.
        if filters.model:
            model_slug = self._model_slug(filters.brand, filters.model)
            if model_slug:
                params["search[filter_enum_model]"] = model_slug

        #
        # O Standvirtual envia sempre este parâmetro.
        #

        params["search[advanced_search_expanded]"] = "true"

        #
        # DEBUG
        #

        #print("\n========== URL BUILDER ==========")
        #print(f"Brand  : {filters.brand}")
        #print(f"Model  : {filters.model}")
        #print(f"Path   : {path}")
        #print(f"Params : {params}")

        if not params:

            return path

        url = f"{path}?{urlencode(params)}"

        return url

    @classmethod
    def _slug(
        cls,
        value: str,
    ) -> str:

        value = value.strip().lower()

        #
        # Marca conhecida
        #

        if value in cls.BRAND_SLUGS:

            return cls.BRAND_SLUGS[value]

        #
        # Comportamento por defeito
        #

        return value.replace(" ", "-")

    def _model_slug(
        self,
        brand: str | None,
        model: str,
    ) -> str:
        """Return the site slug for a model, using MODEL_SLUGS when available."""

        if not model:
            return self._slug("")

        b = (brand or "").strip().lower()
        m = model.strip().lower().replace(" ", "").replace("-", "")

        key = (b, m)

        if key in self.MODEL_SLUGS:
            return self.MODEL_SLUGS[key]

        # Fallback to default slugging
        return self._slug(model)
