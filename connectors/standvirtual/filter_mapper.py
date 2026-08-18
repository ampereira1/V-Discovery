from __future__ import annotations

from models.filters.vehicle_filter import VehicleFilters


class StandvirtualFilterMapper:
    """
    Converte VehicleFilters para os parâmetros
    utilizados pelo Standvirtual.
    """

    #
    # Alguns modelos necessitam de um código interno
    # do Standvirtual.
    #

    MODEL_CODES = {

        ("mercedes", "ml270"): "classe-m",

    }

    def to_query(
        self,
        filters: VehicleFilters,
    ) -> dict[str, str]:

        params: dict[str, str] = {}

        #
        # Preço
        #

        if filters.min_price is not None:
            params["search[filter_float_price:from]"] = str(
                int(filters.min_price)
            )

        if filters.max_price is not None:
            params["search[filter_float_price:to]"] = str(
                int(filters.max_price)
            )

        #
        # Ano
        #

        if filters.min_year is not None:
            params["search[filter_float_year:from]"] = str(
                filters.min_year
            )

        if filters.max_year is not None:
            params["search[filter_float_year:to]"] = str(
                filters.max_year
            )

        #
        # Quilómetros
        #

        if filters.min_mileage is not None:
            params["search[filter_float_mileage:from]"] = str(
                filters.min_mileage
            )

        if filters.max_mileage is not None:
            params["search[filter_float_mileage:to]"] = str(
                filters.max_mileage
            )

        #
        # Marca
        #

        if filters.brand:
            params["search[filter_enum_make]"] = filters.brand

        #
        # Modelo
        #

        if filters.model:
            params["search[filter_enum_model]"] = filters.model

        #
        # Código interno do modelo (quando necessário)
        #

        if filters.brand and filters.model:

            key = (

                filters.brand.lower().strip(),

                filters.model.lower().replace(" ", ""),

            )

            code = self.MODEL_CODES.get(key)

            if code:

                params["search[filter_enum_engine_code]"] = code

        #
        # Combustível
        #

        if filters.fuel:
            params["search[filter_enum_fuel_type]"] = filters.fuel

        #
        # Caixa
        #

        if filters.gearbox:
            params["search[filter_enum_gearbox]"] = filters.gearbox

        #
        # Nacional
        #
        # Ainda não sabemos qual é o parâmetro correto
        # utilizado pelo Standvirtual.
        #

        return params

    # Duplicate to_query removed — the above implementation (with MODEL_CODES
    # and engine-code mapping) is preserved.