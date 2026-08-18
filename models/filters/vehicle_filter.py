from __future__ import annotations

from models.filters.base_filters import BaseFilters


class VehicleFilters(BaseFilters):
    """
    Filtros estruturados para uma pesquisa.
    """

    # Marca / Modelo
    brand: str | None = None
    model: str | None = None

    # Preço
    min_price: float | None = None
    max_price: float | None = None

    # Ano
    min_year: int | None = None
    max_year: int | None = None

    # Quilómetros
    min_mileage: int | None = None
    max_mileage: int | None = None

    # Características
    fuel: str | None = None
    gearbox: str | None = None
    body_type: str | None = None
    colour: str | None = None

    # Origem
    national: bool | None = None

    # Localização
    location: str | None = None