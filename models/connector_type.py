from __future__ import annotations

from enum import StrEnum


class ConnectorType(StrEnum):
    """
    Tipos de connectors suportados pelo V-Discovery.
    """

    MARKETPLACE = "marketplace"

    NEWS = "news"

    FORUM = "forum"