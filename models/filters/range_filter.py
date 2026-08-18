from __future__ import annotations

from pydantic import BaseModel


class RangeFilter(BaseModel):
    """
    Representa um intervalo de valores.
    """

    min: int | float | None = None

    max: int | float | None = None