from __future__ import annotations

from pydantic import BaseModel

from models.connector_type import ConnectorType


class ConnectorInfo(BaseModel):

    name: str

    connector_type: ConnectorType

    enabled: bool = True

    priority: int = 100

    timeout: int = 30

    max_pages: int = 1