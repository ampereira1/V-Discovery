from __future__ import annotations

from models.base_listing import BaseListing


class VehicleListing(BaseListing):
    """
    Representa um anúncio de um veículo.
    """

    # Informação básica

    brand: str | None = None

    model: str | None = None

    year: int | None = None

    # Características técnicas

    mileage: int | None = None

    fuel: str | None = None

    gearbox: str | None = None

    power: int | None = None          # cv

    engine: int | None = None         # cilindrada em cm³

    # Características adicionais

    doors: int | None = None

    seats: int | None = None

    colour: str | None = None

    national: bool | None = None