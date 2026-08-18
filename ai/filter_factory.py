from __future__ import annotations

from models.connector_type import ConnectorType

from models.filters.base_filters import BaseFilters
from models.filters.vehicle_filter import VehicleFilters


class FilterFactory:
    """
    Responsável por criar o tipo correto de filtros
    para cada domínio suportado.
    """

    _FILTERS: dict[ConnectorType, type[BaseFilters]] = {

        ConnectorType.MARKETPLACE: VehicleFilters,

    }

    @classmethod
    def from_json(
        cls,
        domain: ConnectorType,
        json_data: str,
    ) -> BaseFilters:
        """
        Converte o JSON devolvido pelo LLM
        no modelo de filtros correto.
        """

        filter_class = cls._get_filter_class(domain)

        return filter_class.model_validate_json(json_data)

    @classmethod
    def schema(
        cls,
        domain: ConnectorType,
    ) -> dict:
        """
        Devolve o JSON Schema do modelo
        correspondente ao domínio.
        """

        filter_class = cls._get_filter_class(domain)

        return filter_class.model_json_schema()

    @classmethod
    def _get_filter_class(
        cls,
        domain: ConnectorType,
    ) -> type[BaseFilters]:
        """
        Obtém a classe de filtros associada
        ao domínio.
        """

        try:

            return cls._FILTERS[domain]

        except KeyError as exc:

            raise ValueError(

                f"Não existe um modelo de filtros para o domínio '{domain}'."

            ) from exc